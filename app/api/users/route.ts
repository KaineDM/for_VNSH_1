import { callBackend } from '@/lib/backend-api'

export function GET() {
  return callBackend('/users', 'GET')
}

export function POST(request: Request) {
  return callBackend('/users', 'POST', request)
}
