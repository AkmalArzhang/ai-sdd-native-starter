import type { paths } from "@api-contract";
import createClient from "openapi-fetch";

const apiOrigin = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");
export const apiDocsUrl = `${apiOrigin}/docs`;
export type GetToken = () => Promise<string | null>;
export type ApiClient = ReturnType<typeof createApiClient>;

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly code: string,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export function createApiClient(getToken?: GetToken, fetcher?: typeof fetch) {
  const client = createClient<paths>({ baseUrl: apiOrigin, fetch: fetcher });
  client.use({
    async onRequest({ request }) {
      const token = await getToken?.();
      if (token) request.headers.set("Authorization", `Bearer ${token}`);
      return request;
    },
    async onResponse({ response }) {
      if (response.ok) return;
      const body: unknown = await response
        .clone()
        .json()
        .catch(() => undefined);
      if (body && typeof body === "object" && "error" in body) {
        const { error } = body;
        if (
          error &&
          typeof error === "object" &&
          "code" in error &&
          typeof error.code === "string" &&
          "message" in error &&
          typeof error.message === "string"
        ) {
          throw new ApiError(response.status, error.code, error.message);
        }
      }
      throw new ApiError(
        response.status,
        "request_failed",
        "The API request failed.",
      );
    },
  });
  return client;
}

export function requiredData<T>(data: T | undefined): T {
  if (data === undefined)
    throw new Error("The API returned an empty response.");
  return data;
}

export function errorMessage(error: unknown, fallback: string) {
  return error instanceof ApiError ? error.message : fallback;
}
