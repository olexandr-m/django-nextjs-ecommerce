import { baseApiSlice } from "@/lib/redux/base-api-slice";
import * as T from "../types/api";

export const authApiSlice = baseApiSlice.injectEndpoints({
  endpoints: (builder) => ({
    register: builder.mutation<T.RegisterResponse, T.RegisterData>({
      query: (credentials) => ({
        url: "/auth/register/",
        method: "POST",
        body: credentials,
      }),
    }),

    activate: builder.mutation<T.ActivateResponse, T.ActivateData>({
      query: (data) => ({
        url: "/auth/activation/",
        method: "POST",
        body: data,
      }),
    }),

    resendActivation: builder.mutation<T.ResendActivationResponse, T.ResendActivationData>({
      query: (data) => ({
        url: "/auth/resend-activation/",
        method: "POST",
        body: data,
      }),
    }),
  }),
});

export const { useRegisterMutation, useActivateMutation, useResendActivationMutation } = authApiSlice;
