import { callBackend } from '@/lib/backend-api'

export function GET() {
  return callBackend('/pets', 'GET')
}

export function POST(request: Request) {
  return callBackend('/pets', 'POST', request)
}
