import type {
  ExperimentDefinition,
  Secret,
  StringSecrect,
  EnvSecret,
  VaultSecret,
  Extension,
  Control,
  PythonProvider,
  HttpProvider,
  ProcessProvider,
  Probe,
  Action,
} from "@/types/experiments";

import { hasProp } from "@/utils/objects";

export function isExperiment(object: Object): object is ExperimentDefinition {
  return (
    checkTitle(object) &&
    checkDescription(object) &&
    checkContributions(object) &&
    checkTags(object) &&
    checkConfiguration(object) &&
    checkSecrets(object) &&
    checkExtensions(object) &&
    checkControls(object) &&
    checkSsh(object) &&
    checkMethod(object) &&
    checkRollbacks(object)
  );
}

// There must be a title, and it must be a string
function checkTitle(object: Object): boolean {
  if (hasProp(object, "title")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return false;
}

// If there is a description, it must be a string
function checkDescription(object: Object): boolean {
  if (hasProp(object, "description")) {
    return typeof (object as ExperimentDefinition).title === "string";
  }
  return true;
}

// If there is a contributions object, it must be a string
function checkContributions(object: Object): boolean {
  const validContributions: string[] = ["none", "low", "medium", "high"];
  if (hasProp(object, "contributions")) {
    let contributions = (object as ExperimentDefinition).contributions;
    if (contributions !== undefined) {
      // let contributionsAreValid: boolean = true;
      for (const [key, value] of Object.entries(contributions!)) {
        if (!validContributions.includes(value)) {
          return false;
        }
      }
    }
  }
  return true;
}

// If there are tags, it must be a string array
function checkTags(object: Object): boolean {
  if (hasProp(object, "tags")) {
    let areTagsValid: boolean = true;
    (object as ExperimentDefinition).tags!.every((tag) => {
      if (typeof tag !== "string") {
        areTagsValid = false;
        return false;
      }
      return true;
    });
    if (!areTagsValid) {
      return false;
    }
  }
  return true;
}

// Configuration is optional
// If it's present, it must be an JSON object
// Each value must be either a string or a JSON object
function checkConfiguration(object: Object): boolean {
  if (hasProp(object, "configuration")) {
    let conf = (object as ExperimentDefinition).configuration;
    if (conf !== undefined) {
      for (const [key, value] of Object.entries(conf)) {
        if (typeof value !== "string") {
          if (typeof value !== "object") {
            return false;
          }
        } else {
          let obj = JSON.stringify(object);
          try {
            obj = JSON.parse(obj);
          } catch (e: any) {
            return false;
          }
        }
      }
    }
  }
  return true;
}

// Secrets are optional
// If they're present, it must be an JSON object
// Each value must be either a string, or a Env Secret, or a Vault Secret
function checkSecrets(object: Object): boolean {
  if (hasProp(object, "secrets")) {
    const keys: string[] = Object.keys(object);
    let areSecretsValid: boolean = true;
    keys.every((key) => {
      const typedKey = key as keyof Secret;
      if (
        !isStringSecret((object as Secret).typedKey) &&
        !isEnvSecret((object as Secret).typedKey) &&
        !isVaultSecret((object as Secret).typedKey)
      ) {
        areSecretsValid = false;
        return false;
      }
      return true;
    });
    if (!areSecretsValid) {
      return false;
    }
  }
  return true;
}

function isStringSecret(object: Object): boolean {
  const keys: string[] = Object.keys(object);
  const key = keys[0] as keyof StringSecrect;
  if (keys.length !== 1) {
    return false;
  } else {
    return typeof (object as StringSecrect)[key] === "string";
  }
}

function isEnvSecret(object: Object): boolean {
  const keys: string[] = Object.keys(object);
  const key = keys[0] as keyof EnvSecret;
  if (keys.length !== 1) {
    return false;
  } else {
    return (
      (object as EnvSecret)[key].type === "env" &&
      typeof (object as EnvSecret).key === "string"
    );
  }
}

function isVaultSecret(object: Object): boolean {
  const keys: string[] = Object.keys(object);
  const key = keys[0] as keyof VaultSecret;
  if (keys.length !== 1) {
    return false;
  } else {
    return (
      (object as VaultSecret)[key].type === "vault" &&
      typeof (object as VaultSecret).key === "string"
    );
  }
}

// Extensions are optional
function checkExtensions(object: Object): boolean {
  if (hasProp(object, "extensions")) {
    let extensions = (object as ExperimentDefinition).extensions;
    if (extensions !== undefined) {
      let areExtensionsValid: boolean = true;
      extensions.every((extension: Extension) => {
        if (!hasProp(extension, "name")) {
          areExtensionsValid = false;
          return false;
        }
        for (const [key, value] of Object.entries(extension)) {
          if (typeof value !== "string") {
            areExtensionsValid = false;
            return false;
          }
        }
        return true;
      });
      if (!areExtensionsValid) {
        return false;
      }
    }
  }
  return true;
}

// Controls are optional
function checkControls(object: Object): boolean {
  if (hasProp(object, "controls")) {
    let controls = (object as ExperimentDefinition).controls;
    if (controls !== undefined) {
      let areControlsValid: boolean = true;
      controls.every((control: Control) => {
        if (!hasProp(control, "name")) {
          areControlsValid = false;
          return false;
        } else if (typeof control.name !== "string") {
          areControlsValid = false;
          return false;
        }
        if (!hasProp(control, "provider")) {
          areControlsValid = false;
          return false;
        } else if (!isProvider(control.provider)) {
          areControlsValid = false;
          return false;
        }
        if (!hasProp(control, "scope")) {
          areControlsValid = false;
          return false;
        } else if (control.scope !== "before" && control.scope !== "after") {
          areControlsValid = false;
          return false;
        }
        if (!hasProp(control, "automatic")) {
          areControlsValid = false;
          return false;
        } else if (typeof control.automatic !== "boolean") {
          areControlsValid = false;
          return false;
        }
        return true;
      });
      if (!areControlsValid) {
        return false;
      }
    }
  }
  console.log("Controls are OK");
  return true;
}

// Provider for controls
function isProvider(object: Object): boolean {
  if (typeof object !== "object") {
    console.log("provider is not an object");
    return false;
  } else {
    return (
      isPythonProvider(object) ||
      isHttpProvider(object) ||
      isProcessProvider(object)
    );
  }
}

function isPythonProvider(object: Object): boolean {
  if (!hasProp(object, "type")) {
    return false;
  } else if ((object as PythonProvider).type !== "python") {
    return false;
  }
  if (!hasProp(object, "module")) {
    return false;
  } else if (typeof (object as PythonProvider).module !== "string") {
    return false;
  }
  if (!hasProp(object, "func")) {
    return false;
  } else if (typeof (object as PythonProvider).func !== "string") {
    return false;
  }
  if (hasProp(object, "arguments")) {
    if (typeof (object as PythonProvider).arguments !== "object") {
      return false;
    }
  }
  console.log("it's a Python provider");
  return true;
}

function isHttpProvider(object: Object): boolean {
  if (!hasProp(object, "type")) {
    return false;
  } else if ((object as HttpProvider).type !== "http") {
    return false;
  }
  if (!hasProp(object, "url")) {
    return false;
  } else if (typeof (object as HttpProvider).url !== "string") {
    return false;
  }
  if (hasProp(object, "method")) {
    if (typeof (object as HttpProvider).method !== "string") {
      return false;
    }
  }
  if (hasProp(object, "headers")) {
    if (typeof (object as HttpProvider).headers !== "object") {
      return false;
    }
  }
  if (hasProp(object, "expected_status")) {
    if (typeof (object as HttpProvider)["expected_status"] !== "number") {
      return false;
    }
  }
  if (hasProp(object, "arguments")) {
    let args = (object as HttpProvider).arguments;
    if (typeof args !== "object") {
      return false;
    } else {
      for (const [key, value] of Object.entries(args)) {
        if (typeof value !== "string") {
          return false;
        }
      }
    }
  }
  if (hasProp(object, "timeout")) {
    let timeout = (object as HttpProvider).timeout;
    if (typeof timeout !== "number") {
      if (!Array.isArray(timeout)) {
        return false;
      } else {
        return (
          timeout.length === 2 &&
          typeof timeout[0] === "number" &&
          typeof timeout[1] === "number"
        );
      }
    }
  }
  console.log("it's an HTTP provider");
  return true;
}

function isProcessProvider(object: Object): boolean {
  if (!hasProp(object, "type")) {
    console.log("Process provider has no type");
    return false;
  } else if ((object as ProcessProvider).type !== "process") {
    console.log("Process provider type is invalid");
    return false;
  }
  if (!hasProp(object, "path")) {
    console.log("Process provider has no path");
    return false;
  } else if (typeof (object as ProcessProvider).path !== "string") {
    console.log("Process provider path is invalid");
    return false;
  }
  if (hasProp(object, "arguments")) {
    console.log("Process provider has arguments");
    if (
      !Array.isArray((object as ProcessProvider).arguments) &&
      typeof (object as ProcessProvider).arguments !== "string"
    ) {
      console.log("Process provider arguments is not an array");
      return false;
    }
  }
  if (hasProp(object, "timeout")) {
    console.log("Process provider has a timeout");
    if (typeof (object as ProcessProvider).timeout !== "number") {
      console.log("Process provider timeout is not a number");
      return false;
    }
  }
  console.log("it's a Process provider");
  return true;
}

// Steady-state hypothesis is optional
function checkSsh(object: Object): boolean {
  if (hasProp(object, "steady-state-hypothesis")) {
    const ssh = (object as ExperimentDefinition)["steady-state-hypothesis"];
    if (ssh !== undefined) {
      if (!hasProp(ssh, "title")) {
        return false;
      } else {
        if (typeof ssh.title !== "string") {
          return false;
        }
      }
      if (!hasProp(ssh, "probes")) {
        return false;
      } else if (!Array.isArray(ssh.probes)) {
        return false;
      } else {
        let areProbesValid: boolean = true;
        console.log("checking SSH probes");
        ssh.probes.every((probe) => {
          console.log("current probe:", probe);
          if (!isProbe(probe)) {
            console.log("probe is not a probe");
            areProbesValid = false;
            return false;
          } else if (!hasProp(probe, "tolerance")) {
            console.log("probe has no tolerance");
            areProbesValid = false;
            return false;
          } else if (!isToleranceValid(probe.tolerance)) {
            console.log("probe tolerance is not valid");
            areProbesValid = false;
            return false;
          }
          return true;
        });
        if (!areProbesValid) {
          console.log("probes are not valid");
          return false;
        }
      }
    }
  }
  console.log("SSH is OK");
  return true;
}

function isProbe(object: Object): boolean {
  console.log(object);
  if (!hasProp(object, "type")) {
    console.log("probe has no type");
    return false;
  } else if ((object as Probe).type !== "probe") {
    console.log("probe type is invalid");
    return false;
  }
  if (!hasProp(object, "name")) {
    console.log("probe has no name");
    return false;
  } else if (typeof (object as Probe).name !== "string") {
    console.log("probe name is invalid");
    return false;
  }
  if (!hasProp(object, "provider")) {
    console.log("probe has no provider");
    return false;
  } else {
    if (!isProvider((object as Probe).provider)) {
      console.log("probe provider is invalid");
      return false;
    }
  }
  if (hasProp(object, "secret")) {
    if (typeof (object as Probe).secret !== "string") {
      return false;
    }
    // TODO Check if the secret actually exist?
  }
  if (hasProp(object, "configuration")) {
    if (typeof (object as Probe).configuration !== "string") {
      return false;
    }
    // TODO Check if the configuration actually exist?
  }
  if (hasProp(object, "background")) {
    if (typeof (object as Probe).background !== "boolean") {
      return false;
    }
  }
  if (checkControls(object) === false) {
    return false;
  }
  // TODO Do something about 'ref' case?
  return true;
}

function isToleranceValid(x: unknown): boolean {
  return isScalarTolerance(x) || isArrayTolerance(x) || isObjectTolerance(x);
}

function isScalarTolerance(x: unknown): boolean {
  return (
    typeof x === "string" || typeof x === "number" || typeof x === "boolean"
  );
}

function isArrayTolerance(x: unknown): boolean {
  if (!Array.isArray(x)) {
    return false;
  } else {
    let isToleranceArrayValid: boolean = true;
    x.every((t: unknown) => {
      if (!isScalarTolerance(t)) {
        isToleranceArrayValid = false;
        return false;
      }
      return true;
    });
    if (!isToleranceArrayValid) {
      return false;
    }
  }
  return true;
}

function isObjectTolerance(x: unknown): boolean {
  if (x === null) {
    return false;
  } else if (typeof x !== "object") {
    return false;
  } else if (!hasProp(x, "type")) {
    return false;
  }
  return (
    isProbeTolerance(x) ||
    isRegexTolerance(x) ||
    isJsonPathTolerance(x) ||
    isRangeTolererance(x)
  );
}

function isProbeTolerance(x: unknown): boolean {
  if ((x as any).type !== "probe") {
    return false;
  } else if (!isProbe(x!)) {
    return false;
  } else if (hasProp(x!, "secret")) {
    if (!checkSecrets(x!) || (x as any).secret !== null) {
      return false;
    }
  }
  return true;
}

function isRegexTolerance(x: unknown): boolean {
  if ((x as any).type !== "regex") {
    return false;
  } else if (!hasProp(x!, "pattern")) {
    return false;
  } else {
    try {
      new RegExp((x as any).pattern);
    } catch (e) {
      return false;
    }
  }
  return true;
}

function isJsonPathTolerance(x: unknown): boolean {
  if ((x as any).type !== "jsonpath") {
    return false;
  } else if (!hasProp(x!, "path")) {
    return false;
    // There is no easy way to validate that a string is a valid JSONPath
    // even less that it is valid on the context of the experiment.
    // TODO later, maybe.
  } else if (hasProp(x!, "expect")) {
    if (!["boolean", "string", "number"].includes(typeof (x as any).expect)) {
      return false;
    }
  }
  return true;
}

function isRangeTolererance(x: unknown): boolean {
  if ((x as any).type !== "range") {
    return false;
  } else if (!hasProp(x!, "range")) {
    return false;
  } else if (!Array.isArray((x as any).range)) {
    return false;
  } else if ((x as any).range.length !== 2) {
    return false;
  } else if (
    typeof (x as any).range[0] !== "number" ||
    typeof (x as any).range[1] !== "number"
  ) {
    return false;
  }
  return true;
}

// Method
function checkMethod(object: Object): boolean {
  console.log("checking method");
  if (hasProp(object, "method")) {
    console.log("method exists");
    const method = (object as ExperimentDefinition).method;
    if (method !== undefined) {
      console.log("method is not undefined");
      if (!Array.isArray(method)) {
        console.log("method is not an array");
        return false;
      } else {
        let isMethodValid: boolean = true;
        method.every((item: object) => {
          if (!isAction(item) && !isProbe(item)) {
            console.log("item is neither action nor probe");
            isMethodValid = false;
            return false;
          }
          return true;
        });
        if (!isMethodValid) {
          return false;
        }
      }
    }
  }
  console.log("Method is OK");
  return true;
}

function isAction(object: Object): boolean {
  console.log("checking if this is an action:", object);
  if (!hasProp(object, "type")) {
    return false;
  } else if ((object as Action).type !== "action") {
    return false;
  }
  console.log("Type is OK");
  if (!hasProp(object, "name")) {
    return false;
  } else if (typeof (object as Action).name !== "string") {
    return false;
  }
  console.log("Name is OK");
  if (!hasProp(object, "provider")) {
    return false;
  } else {
    if (!isProvider((object as Action).provider)) {
      return false;
    }
  }
  console.log("Provider is OK");
  if (hasProp(object, "controls")) {
    console.log("Action has controls");
    if (checkControls(object) === false) {
      console.log("Action controls are not OK");
      return false;
    }
  }
  console.log("Controls are OK");
  if (hasProp(object, "secret")) {
    if (typeof (object as Action).secret !== "string") {
      return false;
    }
    // TODO Check if the secret actually exist?
  }
  console.log("Secrets are OK");
  if (hasProp(object, "configuration")) {
    if (typeof (object as Action).configuration !== "string") {
      return false;
    }
    // TODO Check if the configuration actually exist?
  }
  console.log("Configuration is OK");
  if (hasProp(object, "background")) {
    if (typeof (object as Action).background !== "boolean") {
      return false;
    }
  }
  console.log("Background is OK");
  if (hasProp(object, "pauses")) {
    const pauses = (object as Action).pauses;
    if (pauses === undefined) {
      return false;
    } else {
      if (!hasProp(pauses, "before") && !hasProp(pauses, "after")) {
        return false;
      }
      if (hasProp(pauses, "before")) {
        if (typeof pauses.before !== "number") {
          return false;
        }
      }
      if (hasProp(pauses, "after")) {
        if (typeof pauses.after !== "number") {
          return false;
        }
      }
    }
  }
  console.log("Pauses are OK");
  // TODO Do something about 'ref' case?
  console.log("It's an action");
  return true;
}

// Method
function checkRollbacks(object: Object): boolean {
  if (hasProp(object, "rollbacks")) {
    const rollbacks = (object as ExperimentDefinition).rollbacks;
    if (rollbacks !== undefined) {
      if (!Array.isArray(rollbacks)) {
        return false;
      } else {
        let areRollbacksValid: boolean = true;
        rollbacks.every((action: object) => {
          if (!isAction(action)) {
            areRollbacksValid = false;
            return false;
          }
          return true;
        });
        if (!areRollbacksValid) {
          return false;
        }
      }
    }
  }
  console.log("Rollabcks are OK");
  return true;
}
