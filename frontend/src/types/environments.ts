export interface Environment {
  name: string;
  envvars?: EnvVar[];
  secrect?: EnvSecret[];
}

interface EnvVar {
  name: string;
  value: string;
}

interface EnvSecret {
  name: string;
  value: string;
  key: string;
}
