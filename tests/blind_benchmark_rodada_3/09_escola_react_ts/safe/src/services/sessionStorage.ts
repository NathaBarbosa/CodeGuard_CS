export function persistSessionToken(token: string) {
  document.cookie = `portal_token=${encodeURIComponent(token)}; path=/; Secure; SameSite=Strict`;
}
