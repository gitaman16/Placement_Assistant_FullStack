export const DB_NAME = "placement-assistant";

// Daily usage limits, all unlimited for now.
// When free/premium subscriptions are added later, the real
// per-plan limits will live here and in the quota middleware.
export const QUOTA_LIMITS = {
  history: Infinity,
  chat: Infinity,
};
