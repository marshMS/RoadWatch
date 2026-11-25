export type User = {
  id: number;
  email: string;
  full_name: string;
  phone: string;
};

export type TokenPair = {
  access: string;
  refresh: string;
};

export type RegisterPayload = {
  full_name: string;
  email: string;
  phone: string;
  password: string;
  re_password: string;
};
