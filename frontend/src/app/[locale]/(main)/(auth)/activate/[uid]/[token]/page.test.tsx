import translations from "@/locales/en/auth.json";
import { render, screen, setMessages } from "@tests/test-utils";
import ActivationServerPage, { generateMetadata } from "./page";

vi.mock("./activation-pag", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./activation-pag")>();
  return {
    ...actual,
    default: () => <div data-testid="activation-page">Mocked Activation Page</div>,
  };
});

const mockParams = Promise.resolve({
  uid: "test-uid",
  token: "test-token",
});

describe("ActivationServerPage", () => {
  beforeEach(() => {
    setMessages({});
  });

  it("renders child components", async () => {
    const Page = await ActivationServerPage({ params: mockParams });
    render(Page);

    expect(screen.getByTestId("activation-page")).toBeInTheDocument();
  });

  it("generates correct metadata", async () => {
    setMessages(translations.activation);
    const metadata = await generateMetadata();

    expect(metadata).toEqual({
      title: "Activation | E-commerce",
      description:
        "Confirm your registration and activate your account to start shopping. Secure your profile and get full access to our store.",
      robots: {
        index: false,
        follow: false,
      },
    });
  });
});
