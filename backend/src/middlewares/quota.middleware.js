import { asyncHandler } from "../utils/asyncHandler.js";
import { ApiError } from "../utils/ApiError.js";
import { QUOTA_LIMITS } from "../constants.js";

// Central place for ALL usage limit logic.
// Subscriptions are not built yet, so every limit is unlimited for now.
// When free/premium plans are added later, only this file (and QUOTA_LIMITS
// in constants.js) needs to change - route handlers stay untouched.
export const checkQuota = (type) =>
  asyncHandler(async (req, _res, next) => {
    const limit = QUOTA_LIMITS[type];
    if (limit === undefined) {
      throw new ApiError(500, `Unknown quota type: ${type}`);
    }

    if (limit === Infinity) {
      return next();
    }

    // TODO (subscriptions): count today's usage for req.user,
    // compare with the plan limit and throw 429 when exceeded
    next();
  });
