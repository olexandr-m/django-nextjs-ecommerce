import { ApiResponse } from "@/types";
import { User } from "./models";

export interface RegisterData {
  email: string;
  username: string;
  password: string;
  confirmed_password: string;
}
export type RegisterResponse = ApiResponse<{ user: User }>;

export interface ActivateData {
  uid: string;
  token: string;
}
export type ActivateResponse = ApiResponse;

export interface ResendActivationData {
  email: string;
}
export type ResendActivationResponse = ApiResponse;

export interface LoginData {
  email: string;
  password: string;
}
export type LoginResponse = ApiResponse<{
  pending_token: string;
}>;
