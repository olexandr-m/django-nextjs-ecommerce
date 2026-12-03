import translations from "@/locales/en/auth.json";
import { render, screen, setMessages } from "@tests/test-utils";
import LoginPage, { generateMetadata } from "./page";

vi.mock("@/features/auth/components/forms", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/features/auth/components/forms")>();
  return {
    ...actual,
    LoginForm: () => <div data-testid="login-form">Login Form</div>,
  };
});

describe("LoginPage", () => {
  beforeEach(() => {
    setMessages({});
    vi.resetAllMocks();
  });

  it("renders all components", async () => {
    const Page = await LoginPage();
    render(Page);

    expect(screen.getByTestId("auth-form-header")).toBeInTheDocument();
    expect(screen.getByTestId("login-form")).toBeInTheDocument();
  });

  it("generates correct metadata", async () => {
    setMessages(translations.login);
    const metadata = await generateMetadata();

    expect(metadata).toEqual({
      title: "Login | E-commerce",
      description: "Sign in to your account to access your profile, orders, and personalized settings.",
      robots: {
        index: false,
        follow: false,
      },
    });
  });

  it("renders correct translation keys", async () => {
    render(await LoginPage());

    expect(screen.getByRole("heading", { level: 2, name: "title" })).toBeInTheDocument();
    expect(screen.getByText("do_not_have_account")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "sign_up" })).toBeInTheDocument();
  });

  it("renders register link", async () => {
    render(await LoginPage());
    const link = screen.getByRole("link", { name: "sign_up" });

    expect(link).toHaveAttribute("href", "/en/register");
  });
});
