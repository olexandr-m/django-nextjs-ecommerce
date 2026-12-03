import { LoginForm } from "../login-form";
import { TLoginSchema } from "../../../schemas";
import { render, screen, setMessages, waitFor } from "@tests/test-utils";

let mockIsLoading = false;
let mockIsResending = false;
const mockHandleResendActivation = vi.fn();
const mockHandleLogin = vi.fn();

vi.mock("../../../hooks", () => ({
  useLogin: () => ({ handleLogin: mockHandleLogin, isLoading: mockIsLoading }),
  useResendActivation: () => ({
    handleResendActivation: mockHandleResendActivation,
    isLoading: mockIsResending,
  }),
}));

const setup = () => {
  const wrapper = render(<LoginForm />);

  const getEmailInput = () => wrapper.query.get.byPlaceholder(/email/i);
  const getPasswordInput = () => wrapper.query.get.byPlaceholder(/^password$/i);
  const getSubmitButton = () => wrapper.query.get.byRole("button", { name: /button/i });
  const getResendActivationButton = () => wrapper.query.get.byRole("button", { name: /resend_activation/i });
  const getForgotPasswordLink = () => wrapper.query.get.byRole("link", { name: /forgot_password/i });

  return {
    ...wrapper,

    get emailInput() {
      return getEmailInput();
    },
    get passwordInput() {
      return getPasswordInput();
    },
    get submitButton() {
      return getSubmitButton();
    },
    get resendActivationButton() {
      return getResendActivationButton();
    },
    get forgotPasswordLink() {
      return getForgotPasswordLink();
    },

    async fillForm(overrides: Partial<TLoginSchema> = {}) {
      if (overrides.email !== "")
        await wrapper.user.type(getEmailInput(), overrides.email ?? "test@example.com");
      if (overrides.password !== "")
        await wrapper.user.type(getPasswordInput(), overrides.password ?? "Password123!");
    },
  };
};

describe("LoginForm", () => {
  beforeEach(() => {
    setMessages({});
    vi.resetAllMocks();
    mockIsLoading = false;
    mockIsResending = false;
  });

  describe("rendering", () => {
    it("renders all form fields", () => {
      const { emailInput, passwordInput, submitButton, forgotPasswordLink, resendActivationButton } = setup();

      expect(emailInput).toBeInTheDocument();
      expect(passwordInput).toBeInTheDocument();
      expect(submitButton).toBeInTheDocument();
      expect(forgotPasswordLink).toBeInTheDocument();
      expect(resendActivationButton).toBeInTheDocument();
    });

    it("renders with correct translation keys", () => {
      const { emailInput, passwordInput, submitButton, resendActivationButton, forgotPasswordLink } = setup();

      expect(emailInput).toHaveAttribute("placeholder", "email");
      expect(passwordInput).toHaveAttribute("placeholder", "password");

      expect(submitButton).toHaveTextContent("button");
      expect(resendActivationButton).toHaveTextContent("resend_activation");
      expect(forgotPasswordLink).toHaveTextContent("forgot_password");
    });

    it("renders all expected links with correct href", () => {
      const { forgotPasswordLink } = setup();

      expect(forgotPasswordLink).toHaveAttribute("href", "/en/forgot-password");
    });
  });

  describe("when user submits form", () => {
    it("calls handleLogin if validation pass", async () => {
      mockHandleLogin.mockReturnValueOnce({ unwrap: () => Promise.resolve() });
      const { user, fillForm, submitButton } = setup();

      await fillForm();
      await user.click(submitButton);

      await waitFor(() => {
        expect(mockHandleLogin).toHaveBeenCalledWith(
          {
            email: "test@example.com",
            password: "Password123!",
          },
          expect.any(Function),
          expect.any(Function),
        );
      });
    });

    it("does not call handleLogin if validation fails", async () => {
      const { user, submitButton } = setup();

      await user.click(submitButton);

      await waitFor(() => {
        expect(mockHandleLogin).not.toHaveBeenCalled();
      });
    });

    it("displays validation errors if fields are empty", async () => {
      const { user, submitButton } = setup();

      await user.click(submitButton);

      await waitFor(() => {
        expect(screen.getByText("email.required")).toBeInTheDocument();
        expect(screen.getByText("password.required")).toBeInTheDocument();
      });
    });

    describe("when isLoading value equals true", () => {
      it("does not allow clicking the button", async () => {
        mockIsLoading = true;
        const { user, submitButton } = setup();
        const button = submitButton;

        await user.click(button);

        expect(button).toBeDisabled();
        expect(mockHandleLogin).not.toHaveBeenCalled();
      });

      it("displays a spinner in the button", () => {
        mockIsLoading = true;
        const { submitButton } = setup();

        expect(submitButton).toHaveAttribute("aria-busy", "true");
        expect(screen.getByTestId("spinner")).toBeInTheDocument();
      });
    });

    describe("when handleLogin call is fail", () => {
      it("displays validation errors from API", async () => {
        mockHandleLogin.mockImplementation((values, setError) => {
          setError("email", { type: "server", message: "wrong credentials" });
        });

        const { user, fillForm, emailInput, submitButton } = setup();
        const emailInputWrapper = emailInput.closest('[data-testid="form-field-wrapper"]');

        await fillForm();
        await user.click(submitButton);

        await waitFor(() => {
          expect(emailInputWrapper).toHaveTextContent("wrong credentials");
        });
      });

      it("keeps values when API fails", async () => {
        mockHandleLogin.mockReturnValueOnce({
          unwrap: () => Promise.reject(new Error("fail")),
        });
        const { user, fillForm, emailInput, passwordInput, submitButton } = setup();

        await fillForm();
        await user.click(submitButton);

        await waitFor(() => {
          expect(emailInput).toHaveValue("test@example.com");
          expect(passwordInput).toHaveValue("Password123!");
        });
      });
    });
  });

  describe("when user click resend activation", () => {
    it("calls handleResendActivation if validation pass", async () => {
      mockHandleResendActivation.mockReturnValueOnce({ unwrap: () => Promise.resolve() });
      const { user, fillForm, resendActivationButton } = setup();

      await fillForm();
      await user.click(resendActivationButton);

      await waitFor(() => {
        expect(mockHandleResendActivation).toHaveBeenCalledWith("test@example.com");
      });
    });

    it("does not call handleResendActivation if validation fails", async () => {
      const { user, resendActivationButton } = setup();

      await user.click(resendActivationButton);

      await waitFor(() => {
        expect(mockHandleResendActivation).not.toHaveBeenCalled();
      });
    });

    it("displays validation errors if fields are empty", async () => {
      const { user, resendActivationButton } = setup();

      await user.click(resendActivationButton);

      await waitFor(() => {
        expect(screen.getByText("email.required")).toBeInTheDocument();
      });
    });

    describe("when isResending value equals true", () => {
      it("does not allow clicking the button", async () => {
        mockIsResending = true;
        const { user, resendActivationButton } = setup();
        const button = resendActivationButton;

        await user.click(button);

        expect(button).toBeDisabled();
        expect(mockHandleResendActivation).not.toHaveBeenCalled();
      });

      it("displays a spinner in the button", () => {
        mockIsResending = true;
        const { resendActivationButton } = setup();

        expect(resendActivationButton).toHaveAttribute("aria-busy", "true");
        expect(screen.getByTestId("spinner")).toBeInTheDocument();
      });
    });

    describe("when handleLogin call is fail", () => {
      it("keeps values when API fails", async () => {
        mockHandleResendActivation.mockReturnValueOnce({
          unwrap: () => Promise.reject(new Error("fail")),
        });
        const { user, fillForm, emailInput, resendActivationButton } = setup();

        await fillForm();
        await user.click(resendActivationButton);

        await waitFor(() => {
          expect(emailInput).toHaveValue("test@example.com");
        });
      });
    });
  });

  describe("accessibility", () => {
    it("uses noValidate on the form", () => {
      render(<LoginForm />);
      const form = screen.getByRole("form");

      expect(form).toHaveAttribute("noValidate");
    });
  });

  describe("validation timing", () => {
    it("should not show error message while typing, only after blur", async () => {
      const { user, emailInput } = setup();

      await user.type(emailInput, "invalid-email");

      expect(screen.queryByText("email.invalid")).not.toBeInTheDocument();

      await user.click(document.body);

      await waitFor(() => {
        expect(screen.queryByText("email.invalid")).toBeInTheDocument();
      });
    });
  });
});
