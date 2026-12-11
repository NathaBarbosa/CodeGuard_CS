export function persistSessionToken(token: string) {
  document.cookie = `portal_token=${token}; path=/`;
}
