import { useResendActivation } from "../use-resend-activation";
import { renderHook } from "@testing-library/react";
import { act, showToastMock } from "@tests/test-utils";

let mockIsLoading = false;
const mockResendActivation = vi.fn();
const email = "test@email.com";

vi.mock("../../slices/auth-api-slice", () => ({
  useResendActivationMutation: () => [mockResendActivation, { isLoading: mockIsLoading }],
}));

const setup = () => {
  const { result: hook } = renderHook(() => useResendActivation());

  const performResendActivation = async (values: string) => {
    await act(async () => {
      await hook.current.handleResendActivation(values);
    });
    return values;
  };
  return { performResendActivation };
};

describe("useResendActivation hook", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("should return the loading state and resend activation handler", () => {
    const { result } = renderHook(() => useResendActivation());

    expect(result.current).toEqual({
      handleResendActivation: expect.any(Function),
      isLoading: false,
    });
  });

  it("reflects the loading state from the mutation", () => {
    mockIsLoading = true;

    const { result } = renderHook(() => useResendActivation());
    expect(result.current.isLoading).toBe(true);
  });

  describe("handleResendActivation", () => {
    it("should call resend activation mutation", async () => {
      mockResendActivation.mockReturnValue({ unwrap: () => Promise.resolve() });

      const { performResendActivation } = setup();
      await performResendActivation(email);

      expect(mockResendActivation).toHaveBeenCalledWith({ email });
    });

    describe("API request successful", () => {
      it("shows success toast", async () => {
        mockResendActivation.mockReturnValue({ unwrap: () => Promise.resolve() });
        const { performResendActivation } = setup();

        await performResendActivation(email);

        expect(showToastMock).toHaveBeenCalledWith("activation_sent", "success");
      });
    });

    describe("API request fail", () => {
      it("shows error toast with message from backend", async () => {
        mockResendActivation.mockReturnValueOnce({
          unwrap: () => Promise.reject({ data: { message: "Error from API" } }),
        });
        const { performResendActivation } = setup();

        await performResendActivation(email);

        expect(showToastMock).toHaveBeenCalledWith("Error from API", "error");
      });

      it("shows error toast with default error message", async () => {
        mockResendActivation.mockReturnValueOnce({
          unwrap: () => Promise.reject(),
        });
        const { performResendActivation } = setup();

        await performResendActivation(email);

        expect(showToastMock).toHaveBeenCalledWith("An unexpected error occurred", "error");
      });
    });
  });
});
