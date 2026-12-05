import { queryOptions } from "@tanstack/react-query";
import { type ApiClient, requiredData } from "./client";

export function readinessQuery(api: ApiClient) {
  return queryOptions({
    queryKey: ["readiness"],
    queryFn: async ({ signal }) =>
      requiredData((await api.GET("/api/v1/ready", { signal })).data),
    retry: false,
    refetchInterval: 30_000,
  });
}

export function profileQuery(api: ApiClient) {
  return queryOptions({
    queryKey: ["profile"],
    queryFn: async ({ signal }) =>
      requiredData((await api.GET("/api/v1/users/me", { signal })).data),
  });
}
