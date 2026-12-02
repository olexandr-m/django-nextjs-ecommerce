import { useActivate } from "@/features/auth/hooks/use-activate";
import { act, render, setMessages } from "@tests/test-utils";
import ActivationPage from "./activation-pag";

const defaultParams = Promise.resolve({ uid: "test_uid", token: "test_token" });
const mockHandleRetry = vi.fn();
const mockUseActivate = (overrides = {}) => {
  (useActivate as any).mockReturnValue({
    isLoading: false,
    isSuccess: false,
    isError: false,
    handleRetry: mockHandleRetry,
    ...overrides,
  });
};

vi.mock("@/features/auth/hooks/use-activate", () => ({
  useActivate: vi.fn(),
}));

const setup = async (params = defaultParams) => {
  let utils;
  await act(async () => {
    utils = render(<ActivationPage params={params} />);
  });
  return utils!;
};

describe("ActivationPage", () => {
  beforeEach(() => {
    setMessages({});
    vi.clearAllMocks();
    mockUseActivate();
  });

  it("renders auth headers", async () => {
    const { query } = await setup();

    expect(query.get.byTestId("auth-form-header")).toBeInTheDocument();
  });

  it("calls useActivate with route params", async () => {
    await setup(defaultParams);

    expect(useActivate).toHaveBeenCalledWith({ uid: "test_uid", token: "test_token" });
  });

  it("calls useActivate with empty strings if params are missing", async () => {
    const incompleteParams = Promise.resolve({ uid: "", token: "" });

    await setup(incompleteParams);

    expect(useActivate).toHaveBeenCalledWith({ uid: "", token: "" });
  });

  it("shows activating state while useActivate is loading", async () => {
    mockUseActivate({ isLoading: true });
    const { query } = await setup();

    expect(query.get.byText("activating")).toBeInTheDocument();
  });

  it("do not render button while useActivate is loading", async () => {
    const { query } = await setup();

    const button = query.find.byRole("link", { name: "button" });

    expect(button).not.toBeInTheDocument();
  });

  it("shows success state if useActivate is success", async () => {
    mockUseActivate({ isSuccess: true });
    const { query } = await setup();

    expect(query.get.byText("success")).toBeInTheDocument();
  });

  it("renders button if useActivate is success", async () => {
    mockUseActivate({ isSuccess: true });
    const { query } = await setup();

    expect(query.get.byRole("link", { name: "button" })).toHaveAttribute("href", "/en/login");
  });

  it("shows error state if useActivate throw error", async () => {
    mockUseActivate({ isError: true });
    const { query } = await setup();

    expect(query.get.byText("error")).toBeInTheDocument();
  });

  it("renders button if useActivate is error", async () => {
    mockUseActivate({ isError: true });
    const { query } = await setup();

    expect(query.get.byRole("link", { name: "button" })).toHaveAttribute("href", "/en/login");
  });

  describe("retry action", () => {
    it("should render retry button if activation is failed", async () => {
      mockUseActivate({ isError: true });
      const { query } = await setup();

      expect(query.get.byRole("button", { name: "retry" }));
    });

    it("should call handleRetry on retry button click", async () => {
      mockUseActivate({ isError: true });
      const { query, user } = await setup();
      const retryButton = query.get.byRole("button", { name: "retry" });

      expect(retryButton);
      await user.click(retryButton as HTMLLinkElement);

      expect(mockHandleRetry).toHaveBeenCalledOnce();
    });
  });
});
