import ast
import importlib
import json
import re
from copy import deepcopy
from itertools import chain
from pathlib import Path
from typing import Any, Dict, List, Literal

import mistune
import orjson
import typer
from mistune.plugins import table
from mistune.util import safe_entity

KEYS = ("name", "type", "default", "required", "title", "description", "placeholder")

cli = typer.Typer()


def ctk_type_to_catalog_type(value: str) -> str:
    match value:
        case "list":
            return "object"
        case "mapping":
            return "object"
        case "string":
            return "string"
        case "number":
            return "number"
        case "integer":
            return "integer"
        case "float":
            return "float"
        case "bool":
            return "boolean"
        case "boolean":
            return "boolean"
        case "str":
            return "string"
    
    return "object"


def catalog_type_to_env_var_type(value: str) -> str | None:
    match value:
        case "object":
            return "json"
        case "number":
            return "float"
        case "integer":
            return "int"
        case "int":
            return "int"
        case "float":
            return "float"
        case "bool":
            return "bool"
        case "boolean":
            return "bool"
        case "string":
            return "str"

    return None


def catalog(md: mistune.Markdown) -> None:
    md.block.register('table', table.TABLE_PATTERN, table.parse_table, before='paragraph')
    md.block.register('nptable', table.NP_TABLE_PATTERN, table.parse_nptable, before='paragraph')

    if md.renderer and md.renderer.NAME == 'reliably':
        md.renderer.register('table', render_table)
        md.renderer.register('table_head', render_table_head)
        md.renderer.register('table_body', render_table_body)
        md.renderer.register('table_row', render_table_row)
        md.renderer.register('table_cell', render_table_cell)


def render_table(renderer, text):
    return ""


def render_table_head(renderer, text):
    return ""


def render_table_body(renderer, text):
    return ""


def render_table_row(renderer, text):
    if renderer.arguments is None:
        return ""

    if renderer.current_argument is not None:
        renderer.arguments.append(renderer.current_argument)
        renderer.current_argument_index = 0

    renderer.current_argument = {
        "name": None,
        "type": None,
        "default": None,
        "required": False,
        "title": None,
        "description": None,
        "placeholder": None,
    }

    return ""


def render_table_cell(renderer: 'ReliablyCatalogRenderer', text: str, align: Any = None, head: bool = False):
    if renderer.arguments is None:
        return ""

    if not head:
        if renderer.current_argument is None:
            renderer.current_argument = {
                "name": None,
                "type": None,
                "default": None,
                "required": False,
                "title": None,
                "description": None,
                "placeholder": None,
            }

        key = KEYS[renderer.current_argument_index]
        renderer.current_argument[key] = text.strip().strip('"')
        if key == "type":
            renderer.current_argument[key] = ctk_type_to_catalog_type(renderer.current_argument[key])

        elif key == "default":
            if text == "null":
                renderer.current_argument[key] = None
            elif text == "true":
                renderer.current_argument[key] = True
            elif text == "false":
                renderer.current_argument[key] = False
            elif text == "false":
                renderer.current_argument[key] = False
            elif text and renderer.current_argument["type"] == "integer":
                renderer.current_argument[key] = int(text)
            elif text and renderer.current_argument["type"] == "float":
                renderer.current_argument[key] = float(text)
            elif text and renderer.current_argument["type"] == "object":
                renderer.current_argument[key] = text.format(**renderer.setup)
            elif not text and renderer.current_argument["type"] == "object":
                renderer.current_argument[key] = None

        renderer.current_argument_index += 1
        
    return ""


class ReliablyCatalogRenderer(mistune.BaseRenderer):
    NAME = 'reliably'

    def __init__(self) -> None:
        super(ReliablyCatalogRenderer, self).__init__()

        self.current_argument = None
        self.current_argument_index = 0
        self.current_fm_key = None
        self.arguments = None
        self.metadata = {}
        self.block: Literal["method", "rollbacks", "hypothesis"] = "method"
        self.tolerance: Any = None
        self.background = False

        self.setup = {}

    def render_token(self, token, state):
        # backward compitable with v2
        func = self._get_method(token['type'])
        attrs = token.get('attrs')

        if 'raw' in token:
            text = token['raw']
        elif 'children' in token:
            text = self.render_tokens(token['children'], state)
        else:
            if attrs:
                return func(**attrs)
            else:
                return func()
        if attrs:
            return func(text, **attrs)
        else:
            return func(text)

    def safe_url(self, url: str) -> str:
        return url

    def text(self, text: str) -> str:
        return text

    def emphasis(self, text: str) -> str:
        return text

    def strong(self, text: str) -> str:
        if text == "Arguments":
            self.arguments = []
        return text

    def link(self, text: str, url: str, title=None) -> str:
        return text

    def image(self, text: str, url: str, title=None) -> str:
        return text

    def codespan(self, text: str) -> str:
        return text

    def linebreak(self) -> str:
        return '\r\n'

    def softbreak(self) -> str:
        return '\n'

    def inline_html(self, html: str) -> str:
        return html

    def paragraph(self, text: str) -> str:
        return text

    def heading(self, text: str, level: int, **attrs) -> str:
        lines = text.split("\n")
        for line in lines:
            params = re.match("^([a-z]*):(.*)$", line)
            if params:
                k, v = params.groups()
                self.current_fm_key = k
                if k == "block":
                    self.block = v.strip()
                elif k == "setup":
                    pass
                elif k == "background":
                    self.background = True if v.strip() else False
                elif k == "tolerance":
                    tolerance = v.strip()
                    self.tolerance = json.loads(tolerance)
                elif k == "assistant":
                    self.metadata[k] = []
                elif k == "config":
                    self.metadata[k] = []
                elif k == "related":
                    self.metadata[k] = []
                else:
                    self.metadata[k] = v.strip()
            else:
                if self.current_fm_key == "setup":
                    line = line.strip().replace("const", "").strip()
                    idx = line.index(" = ")
                    name = line[:idx]
                    value = line[idx+3:].rstrip(";").strip("'")
                    self.setup[name] = value
                elif self.current_fm_key == "assistant":
                    self.metadata[self.current_fm_key].append(line.strip().strip("-").strip())
                elif self.current_fm_key == "config":
                    self.metadata[self.current_fm_key].append(line.strip().strip("-").strip())
                elif self.current_fm_key == "related":
                    self.metadata[self.current_fm_key].append(line.strip().strip("-").strip())
                else:
                    self.metadata[self.current_fm_key] = line.strip()

        self.current_fm_key = None

        return text

    def blank_line(self) -> str:
        return '\n'

    def thematic_break(self) -> str:
        return '\n'

    def block_text(self, text: str) -> str:
        return text

    def block_quote(self, text: str) -> str:
        return text

    def block_html(self, html: str) -> str:
        return html

    def block_error(self, text: str) -> str:
        return text

    def list(self, text: str, ordered: bool, **attrs) -> str:
        return text

    def list_item(self, text: str) -> str:
        return text

    def block_code(self, code, info=None):
        return code


TEMPLATE = {
    "metadata": {
        "name": "",
        "labels": [],
        "annotations": None
    },
    "spec": {
        "provider": "chaostoolkit",
        "type": "experiment",
        "schema": {
            "configuration": []
        },
        "template": {
            "version": "1.0.0",
            "title": "",
            "contributions": {},
            "description": "",
            "tags": [],
            "configuration": {},
            "extensions": [],
            "method": []
        }
    }
}

DESCRIPTIONS = {
    "action": "This experiment will perform an operation against your system. As this action may cause issues, we suggest you play it against a non-production environment first. These kind of experiments allow you to learn how your system reacts to a given change in its state.",
    "probe": "This experiment should perform a non-destructive operation against your system. Still we recommend you try it against a non-production environment. This kind of experiment is useful when you want to measure how your system is performing."
}



@cli.command()
def export(
    source_dir: Path = typer.Option(
        Path("."),
        help="The directory where to read all information"
    ),
    target_file: Path = typer.Option(
        Path("./catalog.json"),
        help="The catalog file where to write all templates"
    ),
) -> None:
    lib = []

    exclude = [
        "reliably-load-inject_gradual_traffic_into_endpoint",
        "reliably-load-load_test_result_field_should_be_greater_than",
        "reliably-load-load_test_result_field_should_be_greater_than",
        "reliably-load-load_test_result_field_should_be",
        "reliably-slo-compute_slo",
        "gcp-lb-inject_traffic_delay",
        "gcp-lb-remove_fault_injection_traffic_policy",
        "gcp-monitoring-get_slo_health"
    ]

    for doc in source_dir.glob("*.md"):
        if doc.stem in exclude:
            continue

        print(f"Parsing {doc}")
        c = doc.read_text()

        md = mistune.create_markdown(
            renderer=ReliablyCatalogRenderer(),
            plugins=[catalog]
        )
        md.parse(c)

        meta = md.renderer.metadata
        args = md.renderer.arguments

        labels = list(set([meta["target"].lower(), meta["category"].lower()]))

        t = {
            "name": meta["name"],
            "ref": doc.stem,
            "type": meta["type"],
            "tags": labels,
            "purpose": meta["description"],
            "background": md.renderer.background,
            "parameters": [],
            "related": None
        }

        related = get_related(meta)
        if related:
            t["related"] = related

        lib.append(t)

        for arg in args:
            ctk_type = arg["type"]
            title = arg["title"] if arg["title"] is not None else arg["name"].replace("_", " ").title()
            t["parameters"].append({
                "title": title,
                "type": ctk_type,
                "key": arg["name"],
                "required": False if arg["required"].lower() in ("false", "no") else True
            })

    target_file.write_bytes(orjson.dumps(lib))
    print(f"Wrote {target_file}")


@cli.command()
def gen(
    source_dir: Path = typer.Option(
        Path("."),
        help="The directory where to read all information"
    ),
    target_file: Path = typer.Option(
        Path("./catalog.json"),
        help="The catalog file where to write all templates"
    ),
) -> None:
    lib = []

    exclude = [
        "reliably-load-inject_gradual_traffic_into_endpoint",
        "reliably-load-load_test_result_field_should_be_greater_than",
        "reliably-load-load_test_result_field_should_be_greater_than",
        "reliably-load-load_test_result_field_should_be",
        "reliably-slo-compute_slo"
    ]

    for doc in source_dir.glob("*.md"):
        if doc.stem in exclude:
            continue

        print(f"Parsing {doc}")
        c = doc.read_text()

        md = mistune.create_markdown(
            renderer=ReliablyCatalogRenderer(),
            plugins=[catalog]
        )
        md.parse(c)

        meta = md.renderer.metadata
        args = md.renderer.arguments

        labels = list(set([meta["target"].lower(), meta["category"].lower()]))

        t = {
            "name": meta["name"],
            "ref": doc.stem,
            "type": meta["type"],
            "tags": labels,
            "purpose": meta["description"],
            "background": md.renderer.background,
            "parameters": [],
            "module": meta["module"],
            "func": meta["name"],
            "related": None
        }

        related = get_related(meta)
        if related:
            t["related"] = related

        lib.append(t)

        for arg in args:
            ctk_type = arg["type"]
            title = arg["title"] if arg["title"] is not None else arg["name"].replace("_", " ").title()
            t["parameters"].append({
                "title": title,
                "type": ctk_type,
                "key": arg["name"],
                "required": False if arg["required"].lower() in ("false", "no") else True
            })

    target_file.write_bytes(orjson.dumps(lib))
    print(f"Wrote {target_file}")


@cli.command()
def run(
    source_dir: Path = typer.Option(
        Path("."),
        help="The directory where to read all information"
    ),
    target_dir: Path = typer.Option(
        Path("."),
        help="The directory where to write all templates"
    ),
    source_filename: Path = typer.Option(
        None,
        help="The name of a file where to read all information"
    ),
) -> None:
    print(source_dir.absolute(), target_dir.absolute())

    for doc in source_dir.glob("*.md"):
        if source_filename and source_filename.name != doc.name:
            continue

        print(f"Parsing {doc}")
        c = doc.read_text()

        md = mistune.create_markdown(
            renderer=ReliablyCatalogRenderer(),
            plugins=[catalog]
        )
        md.parse(c)

        block = md.renderer.block
        meta = md.renderer.metadata
        args = md.renderer.arguments

        labels = list(set([meta["target"], meta["category"]]))

        t = deepcopy(TEMPLATE)
        t["metadata"]["name"] = meta["name"]
        t["metadata"]["labels"] = labels

        related = get_related(meta)
        if related:
            t["spec"]["related"] = related

        extra_configs = get_extra_config_values(meta)

        for arg in args:
            ctk_type = arg["type"]
            title = arg["title"] if arg["title"] is not None else arg["name"].replace("_", " ").title()
            t["spec"]["schema"]["configuration"].append({
                "title": title,
                "key": arg["name"],
                "help": arg.get("description", ""),
                "placeholder": arg.get("placeholder", ""),
                "default": arg["default"],
                "type": ctk_type,
                "required": False if arg["required"].lower() in ("false", "no") else True
            })

            if arg["default"] is None and arg["type"] in ("float", "integer"):
                t["spec"]["schema"]["configuration"][-1].pop("default")

        t["spec"]["template"]["title"] = meta["description"]
        t["spec"]["template"]["description"] = DESCRIPTIONS.get(meta["type"])
        t["spec"]["template"]["tags"] = labels

        if "assistant" in meta:
            t["spec"]["template"]["extensions"] = [{
                "name": "chatgpt",
                "messages": [{"role": "user", "content": q} for q in meta["assistant"]]
            }]

        cfg = t["spec"]["template"]["configuration"]
        for arg in args:
            if "path" in meta and arg["name"] == "cmd":
                continue

            arg_name = arg['name']
            ctk_type = arg["type"]
            evt = catalog_type_to_env_var_type(ctk_type)
            cfg[arg_name] = {
                "type": "env",
                "key": f"RELIABLY_PARAM_{arg_name.upper()}",
            }
            if arg["default"] is not None:
                cfg[arg_name]["default"] = arg["default"]

            if evt is not None:
                cfg[arg_name]["env_var_type"] = evt

        if block == "method":
            t["spec"]["template"]["method"].append({
                "name": meta["name"].replace("_", "-"),
                "type": meta["type"],
                "background": md.renderer.background,
                "provider": get_provider(meta, args)
            })
        elif block == "hypothesis":
            t["spec"]["template"]["steady-state-hypothesis"] = {}
            t["spec"]["template"]["steady-state-hypothesis"]["title"] = "Verify the conditions of your system"
            t["spec"]["template"]["steady-state-hypothesis"]["probes"] = []
            t["spec"]["template"]["steady-state-hypothesis"]["probes"].append({
                "name": meta["name"].replace("_", "-"),
                "type": meta["type"],
                "background": md.renderer.background,
                "tolerance": md.renderer.tolerance,
                "provider": get_provider(meta, args)
            })

        f = target_dir / doc.with_suffix(".json").name
        f.write_bytes(orjson.dumps(t, option=orjson.OPT_INDENT_2))
        print(f"Wrote {f}")


def get_provider(meta: Dict[str, Any], args: List[Dict[str, Any]]) -> Dict[str, Any]:
    if "module" in meta:
        return {
            "type": "python",
            "module": meta["module"],
            "func": meta["name"],
            "arguments": {arg["name"]: "${"+arg['name']+"}" for arg in args}
        }
    elif "path" in meta:
        cmd_args = ""
        for a in args:
            if a["name"] == "cmd":
                cmd_args = a.get("default", "")
        return {
            "type": "process",
            "module": meta["path"],
            "arguments": cmd_args
        }


def get_extra_config_values(meta: Dict[str, Any]) -> Any:
    # 
    # config: |
    #   - uid,str=func:uuid.uuid4()
    
    cfg = meta.get("config")
    if not cfg:
        return None

    extra = {}
    for line in cfg:
        name, value = line.split("=", 1)
        n, t = name.split(",", 1)
        typ, obj = value.split(":", 1)

        match typ:
            case "func":
                mod, f = obj.split(".", 1)
                f_name, params = f.split("(", 1)

                kwargs = get_kwargs(params.rstrip(")"))

                m = importlib.import_module(mod)
                extra[n] = {
                    "type": "env",
                    "key": f"RELIABLY_PARAM_{n.upper()}",
                    "default": cast_to(getattr(m, f_name)(**kwargs), t),
                    "env_var_type": t
                }

    return extra


def cast_to(v: Any, t: str) -> Any:
    match t:
        case "str":
            return str(v)


def get_kwargs(s: str) -> Dict[str, Any]:
    pattern = r'([^=,\s]+)\s*=\s*((?:\d+|".*?"|\[.*?\]|{.*?}|\bTrue\b|\bFalse\b|\bNone\b))'
    matches = re.findall(pattern, s)

    result_dict = {}
    for key, value in matches:
        try:
            result_dict[key] = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            result_dict[key] = value

    return result_dict


def get_related(meta: Dict[str, Any]) -> List[Dict[str, Any]]:
    related = meta.get("related")
    if not related:
        return None

    related_items = []
    for l in related:
        block, name = l.split(":", 1)
        related_items.append({
            "block": block,
            "name": name
        })

    return related_items


if __name__ == "__main__":
    cli()