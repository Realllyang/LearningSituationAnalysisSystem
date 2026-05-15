const DEFAULT_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export function apiUrl(path) {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  return `${DEFAULT_API_BASE_URL}${normalizedPath}`
}

export function assetUrl(path) {
  return path
}
