import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";

let createApiClient: typeof import("./client").createApiClient;

beforeAll(async () => {
  vi.stubEnv("VITE_API_URL", "https://api.example.test");
  ({ createApiClient } = await import("./client"));
});

afterAll(() => vi.unstubAllEnvs());

describe("API client", () => {
  it("sends the current Clerk bearer token and returns typed data", async () => {
    const client = createApiClient(
      async () => "session-token",
      async (input) => {
        expect(input).toBeInstanceOf(Request);
        const request = input as Request;
        expect(request.url).toBe("https://api.example.test/api/v1/ready");
        expect(request.headers.get("Authorization")).toBe(
          "Bearer session-token",
        );
        return Response.json({ status: "ok" });
      },
    );
    expect((await client.GET("/api/v1/ready")).data?.status).toBe("ok");
  });

  it("preserves the status and message from API errors", async () => {
    const client = createApiClient(undefined, async () =>
      Response.json(
        { error: { code: "missing_session", message: "Sign in to continue." } },
        { status: 401 },
      ),
    );
    await expect(client.GET("/api/v1/ready")).rejects.toMatchObject({
      status: 401,
      code: "missing_session",
      message: "Sign in to continue.",
    });
  });
});
