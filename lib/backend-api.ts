import { NextResponse } from 'next/server'

const backendBaseUrl = (process.env.PET_API_URL ?? 'http://127.0.0.1:8000').replace(/\/+$/, '')

type BackendPath = '/pets' | '/users'
type HttpMethod = 'GET' | 'POST'

export async function callBackend(
  path: BackendPath,
  method: HttpMethod,
  request?: Request,
): Promise<Response> {
  try {
    const upstream = await fetch(`${backendBaseUrl}${path}`, {
      method,
      headers: method === 'POST' ? { 'content-type': 'application/json' } : undefined,
      body: method === 'POST' ? await request?.text() : undefined,
      cache: 'no-store',
    })

    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        'content-type': upstream.headers.get('content-type') ?? 'application/json',
        'cache-control': 'no-store',
      },
    })
  } catch {
    return NextResponse.json(
      { detail: 'Не удалось подключиться к API. Проверьте, что backend запущен и PET_API_URL настроен.' },
      { status: 503 },
    )
  }
}
