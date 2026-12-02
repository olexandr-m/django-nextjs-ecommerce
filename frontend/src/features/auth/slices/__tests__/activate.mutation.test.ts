import { authApiSlice } from "../auth-api-slice";
import { activateCredentials } from "../../testing/auth.factory";
import {
  getFetchBody,
  getFetchMethod,
  getFetchUrl,
  mockFetchResponse,
  setupApiStore,
} from "@tests/setup-api-store";

const { store } = setupApiStore();
const credentials = activateCredentials();

describe("authApiSlice > activate", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("calls fetch with correct URL, method and body", async () => {
    mockFetchResponse({});
    await store.dispatch(authApiSlice.endpoints.activate.initiate(credentials));

    expect(global.fetch).toHaveBeenCalledTimes(1);
    expect(getFetchUrl()).toBe("/api/auth/activation/");
    expect(getFetchMethod()).toBe("POST");
    expect(await getFetchBody()).toEqual(credentials);
  });

  it("returns success response", async () => {
    const response = {
      status: 200,
      message: "Activation successful",
    };
    mockFetchResponse(response, 200);

    const result = await store.dispatch(authApiSlice.endpoints.activate.initiate(credentials)).unwrap();

    expect(result).toEqual(response);
    expect(global.fetch).toHaveBeenCalledOnce();
  });

  it("returns validation errors", async () => {
    const response = {
      status: 400,
      message: "Validation failed",
      errors: {
        uid: ["UID required"],
        token: ["Token required"],
      },
    };

    mockFetchResponse(response, 400);

    await expect(
      store.dispatch(authApiSlice.endpoints.activate.initiate(credentials)).unwrap(),
    ).rejects.toMatchObject({
      data: response,
    });
  });

  it("handles network errors", async () => {
    global.fetch = vi.fn().mockRejectedValue(new Error("Network error"));

    await expect(
      store.dispatch(authApiSlice.endpoints.activate.initiate(credentials)).unwrap(),
    ).rejects.toMatchObject({
      status: "FETCH_ERROR",
    });
  });

  it("does not cache mutation results", async () => {
    mockFetchResponse({});

    await store.dispatch(authApiSlice.endpoints.activate.initiate(credentials));

    await store.dispatch(authApiSlice.endpoints.activate.initiate(credentials));

    expect(global.fetch).toHaveBeenCalledTimes(2);
  });
});
