import { useLogin } from "../use-login";
import { TLoginSchema } from "../../schemas";
import { act, renderHook } from "@testing-library/react";
import { loginCredentials } from "../../testing/auth.factory";
import { push, showToastMock } from "@tests/test-utils";

let mockIsLoading = false;
const credentials = loginCredentials();
const mockLogin = vi.fn();
const resetSpy = vi.fn();
const setErrorSpy = vi.fn();

vi.mock("../../slices/auth-api-slice", () => ({
  useLoginMutation: () => [mockLogin, { isLoading: mockIsLoading }],
}));

const setup = () => {
  const { result: hook } = renderHook(() => useLogin());

  const performLogin = async (values: TLoginSchema) => {
    await act(async () => {
      await hook.current.handleLogin(values, setErrorSpy, resetSpy);
    });
    return values;
  };
  return { performLogin };
};

describe("useLogin hook", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("should return the loading state and login handler", () => {
    const { result } = renderHook(() => useLogin());

    expect(result.current).toEqual({
      handleLogin: expect.any(Function),
      isLoading: false,
    });
  });

  it("reflects the loading state from the mutation", () => {
    mockIsLoading = true;

    const { result } = renderHook(() => useLogin());
    expect(result.current.isLoading).toBe(true);
  });

  describe("handleLogin", () => {
    it("should call login mutation", async () => {
      mockLogin.mockReturnValue({ unwrap: () => Promise.resolve() });
      const { performLogin } = setup();

      await performLogin(credentials);

      expect(mockLogin).toHaveBeenCalledWith(credentials);
    });

    it("should throw if there is no pending token in response data", async () => {
      mockLogin.mockReturnValue({ unwrap: () => Promise.resolve({ data: { pending_token: "" } }) });
      const { performLogin } = setup();

      await performLogin(credentials);

      expect(showToastMock).toHaveBeenCalledWith("An unexpected error occurred", "error");
    });

    describe("API request successful", () => {
      it("stores pending token in locale storage", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.resolve({ data: { pending_token: "test_token" } }),
        });
        const setItemSpy = vi.spyOn(Storage.prototype, "setItem");
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(setItemSpy).toHaveBeenCalledWith("pendingToken", "test_token");
      });

      it("shows success toast", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.resolve({ data: { pending_token: "test_token" } }),
        });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(showToastMock).toHaveBeenCalledWith("success_login_message", "success");
      });

      it("redirects to verify otp page", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.resolve({ data: { pending_token: "test_token" } }),
        });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(push).toHaveBeenCalledWith("/verify-otp");
      });

      it("should reset the form values", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.resolve({ data: { pending_token: "test_token" } }),
        });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(resetSpy).toHaveBeenCalled();
      });
    });

    describe("API request fail", () => {
      it("does NOT redirect or reset on failure", async () => {
        mockLogin.mockReturnValue({ unwrap: () => Promise.reject() });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(push).not.toHaveBeenCalled();
        expect(resetSpy).not.toHaveBeenCalled();
      });

      it("should map server errors to form fields", async () => {
        const mockError = { data: { errors: { email: ["taken"] } } };
        mockLogin.mockReturnValue({ unwrap: () => Promise.reject(mockError) });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(setErrorSpy).toHaveBeenCalledWith("email", { message: "taken", type: "server" });
      });

      it("maps multiple server errors to respective fields", async () => {
        const mockError = { data: { errors: { email: ["taken"], password: ["mismatch"] } } };
        mockLogin.mockReturnValue({ unwrap: () => Promise.reject(mockError) });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(setErrorSpy).toHaveBeenCalledWith("email", { message: "taken", type: "server" });
        expect(setErrorSpy).toHaveBeenCalledWith("password", { message: "mismatch", type: "server" });
      });

      it("shows error toast with message from backend", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.reject({ data: { message: "Error from API" } }),
        });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(showToastMock).toHaveBeenCalledWith("Error from API", "error");
      });

      it("shows error toast with default error message", async () => {
        mockLogin.mockReturnValueOnce({
          unwrap: () => Promise.reject(),
        });
        const { performLogin } = setup();

        await performLogin(credentials);

        expect(showToastMock).toHaveBeenCalledWith("An unexpected error occurred", "error");
      });
    });
  });
});
