export default {
  ...(process.env.LIFEAPI_STANDALONE === "1" ? { output: "standalone" } : {}),
  experimental: { cpus: 1 },
  poweredByHeader: false,
  devIndicators: false,
};
