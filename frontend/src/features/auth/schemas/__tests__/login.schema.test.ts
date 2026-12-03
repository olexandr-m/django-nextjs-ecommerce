import { loginSchema } from "../login.schema";

const t = (key: string) => key;
const schema = loginSchema(t);

const validData = {
  email: "user@example.com",
  password: "password123",
};

describe("loginSchema", () => {
  it("should pass with valid data", () => {
    const result = schema.safeParse(validData);

    expect(result.success).toBe(true);
  });

  it("should return valid data on success", () => {
    const result = schema.safeParse(validData);

    expect(result.data).toEqual(validData);
  });

  it("should fail if email field empty", () => {
    const invalidData = { ...validData, email: "" };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("email.required");
  });

  it("should fail if email not a string", () => {
    const invalidData = { ...validData, email: 123 };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("email.invalid");
  });

  it("should fail with invalid email", () => {
    const invalidData = { ...validData, email: "not an email" };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("email.invalid");
  });

  it("should fail if password field empty", () => {
    const invalidData = { ...validData, password: "" };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("password.required");
  });

  it("should fail if password not a string", () => {
    const invalidData = { ...validData, password: {} };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("password.invalid");
  });

  it("should fail if password is too short", () => {
    const invalidData = { ...validData, password: "short" };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain("password.min");
  });

  it("should fail with multiple validation errors", () => {
    const invalidData = {
      ...validData,
      email: "not an email",
      password: "short",
    };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);

    const messages = result.error?.issues.map((e) => e.message);
    expect(messages).toContain("email.invalid");
    expect(messages).toContain("password.min");
  });

  it("should fail if extra fields are present", () => {
    const invalidData = { ...validData, extra: "some data" };
    const result = schema.safeParse(invalidData);

    expect(result.success).toBe(false);
    expect(result.error?.issues[0].message).toContain('Unrecognized key: "extra"');
  });
});
