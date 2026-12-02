import { useActivate } from "../use-activate";
import { renderHook } from "@testing-library/react";
import { activateCredentials } from "../../testing/auth.factory";
import { showToastMock } from "@tests/test-utils";

let mockIsLoading = false;
let mockIsSuccess = false;
let mockIsError = false;
let mockErrors: { data: { errors: Record<string, string[]> } } | null = null;

const mockActivate = vi.fn();
const mockReset = vi.fn();
const credentials = activateCredentials();

vi.mock("../../slices/auth-api-slice", () => ({
  useActivateMutation: () => [
    mockActivate,
    {
      isLoading: mockIsLoading,
      isSuccess: mockIsSuccess,
      isError: mockIsError,
      error: mockErrors,
      reset: mockReset,
    },
  ],
}));

describe("useActivate hook", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockIsLoading = false;
    mockIsSuccess = false;
    mockIsError = false;
    mockErrors = null;
  });

  it("should return the mutation states and retry handler", () => {
    const { result } = renderHook(() => useActivate(credentials));

    expect(result.current).toEqual({
      handleRetry: expect.any(Function),
      isLoading: false,
      isError: false,
      isSuccess: false,
      error: null,
      reset: expect.any(Function),
    });
  });

  it("should trigger activation immediately on mount", () => {
    renderHook(() => useActivate(credentials));

    expect(mockActivate).toHaveBeenCalledWith(credentials);
  });

  it("should not trigger activation if uid or token is missing", () => {
    renderHook(() => useActivate({ uid: "", token: "" }));

    expect(mockActivate).not.toHaveBeenCalled();
  });

  it("should NOT call activate again on re-render", async () => {
    const { rerender } = renderHook(({ params }) => useActivate(params), {
      initialProps: { params: credentials },
    });

    expect(mockActivate).toHaveBeenCalledTimes(1);

    rerender({ params: { ...credentials } });

    expect(mockActivate).toHaveBeenCalledTimes(1);
  });

  it("reflects the loading state from the mutation", () => {
    mockIsLoading = true;
    const { result } = renderHook(() => useActivate(credentials));

    expect(result.current.isLoading).toBe(true);
  });

  describe("handleRetry", () => {
    it("should reset the mutation", async () => {
      const { result } = renderHook(() => useActivate(credentials));

      result.current.handleRetry();

      expect(mockReset).toHaveBeenCalled();
    });

    it("should call activate again", async () => {
      const { result } = renderHook(() => useActivate(credentials));

      result.current.handleRetry();

      expect(mockActivate).toHaveBeenCalledTimes(2);
    });
  });

  it("shows success toast when mutation is successful", () => {
    mockIsSuccess = true;
    renderHook(() => useActivate(credentials));

    expect(showToastMock).toHaveBeenCalledWith("success", "success");
  });

  it("shows error toast when mutation is fail", () => {
    mockIsError = true;
    mockErrors = { data: { errors: { test_field: ["some error"] } } };
    renderHook(() => useActivate(credentials));

    expect(showToastMock).toHaveBeenCalledWith("error", "error");
  });
});
