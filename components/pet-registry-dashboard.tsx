'use client'

import { useMemo, useState, type FormEvent } from 'react'
import useSWR from 'swr'

type Pet = {
  id: number
  name: string
  species: string
  age: number | null
  created_at: string
  owner_id: number | null
}

type User = {
  id: number
  login: string
  email: string
  created_at: string
}

type ApiError = Error & { detail?: unknown }

async function fetcher<T>(url: string): Promise<T> {
  const response = await fetch(url, { cache: 'no-store' })
  const result = await response.json()
  if (!response.ok) {
    const detail = typeof result.detail === 'string' ? result.detail : result.detail?.message
    throw Object.assign(new Error(detail ?? 'Не удалось загрузить данные'), { detail: result.detail })
  }
  return result as T
}

function errorText(error?: ApiError) {
  if (!error) return ''
  if (typeof error.detail === 'string') return error.detail
  return error.message
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date(value))
}

export function PetRegistryDashboard() {
  const { data: pets, error: petsError, isLoading: petsLoading, mutate: refreshPets } = useSWR<Pet[], ApiError>('/api/pets', fetcher)
  const { data: users, error: usersError, isLoading: usersLoading, mutate: refreshUsers } = useSWR<User[], ApiError>('/api/users', fetcher)
  const [speciesFilter, setSpeciesFilter] = useState('')
  const [petSaving, setPetSaving] = useState(false)
  const [userSaving, setUserSaving] = useState(false)
  const [petMessage, setPetMessage] = useState('')
  const [userMessage, setUserMessage] = useState('')

  const visiblePets = useMemo(() => {
    const normalizedFilter = speciesFilter.trim().toLocaleLowerCase('ru-RU')
    return (pets ?? []).filter((pet) => pet.name.toLocaleLowerCase('ru-RU').includes(normalizedFilter)
      || pet.species.toLocaleLowerCase('ru-RU').includes(normalizedFilter))
  }, [pets, speciesFilter])

  async function createPet(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setPetSaving(true)
    setPetMessage('')
    const form = event.currentTarget
    const values = new FormData(form)
    const ageValue = String(values.get('age') ?? '').trim()

    try {
      const response = await fetch('/api/pets', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          name: values.get('name'),
          species: values.get('species'),
          age: ageValue ? Number(ageValue) : null,
        }),
      })
      const result = await response.json()
      if (!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : result.detail?.message ?? 'Не удалось добавить питомца')
      form.reset()
      setPetMessage('Питомец добавлен')
      await refreshPets()
    } catch (error) {
      setPetMessage(error instanceof Error ? error.message : 'Не удалось добавить питомца')
    } finally {
      setPetSaving(false)
    }
  }

  async function createUser(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setUserSaving(true)
    setUserMessage('')
    const form = event.currentTarget
    const values = new FormData(form)

    try {
      const response = await fetch('/api/users', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ login: values.get('login'), email: values.get('email') }),
      })
      const result = await response.json()
      if (!response.ok) throw new Error(typeof result.detail === 'string' ? result.detail : result.detail?.message ?? 'Не удалось зарегистрировать владельца')
      form.reset()
      setUserMessage('Владелец зарегистрирован')
      await refreshUsers()
    } catch (error) {
      setUserMessage(error instanceof Error ? error.message : 'Не удалось зарегистрировать владельца')
    } finally {
      setUserSaving(false)
    }
  }

  const dataError = petsError || usersError
  const loading = petsLoading || usersLoading

  return (
    <main className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border bg-card">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-5 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex size-11 items-center justify-center rounded-xl bg-primary text-primary-foreground" aria-hidden="true">
              <span className="text-lg font-semibold">P</span>
            </div>
            <div>
              <p className="text-sm font-semibold tracking-tight">Pet Registry</p>
              <p className="text-sm text-muted-foreground">Учёт питомцев и их владельцев</p>
            </div>
          </div>
          <span className="rounded-full border border-border px-3 py-1.5 text-sm text-muted-foreground">kainedm</span>
        </div>
      </header>

      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
        <section className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div>
            <p className="mb-2 text-sm font-medium text-primary">ПАНЕЛЬ УПРАВЛЕНИЯ</p>
            <h1 className="text-balance text-3xl font-semibold tracking-tight sm:text-4xl">Реестр питомцев</h1>
            <p className="mt-2 max-w-2xl text-pretty leading-relaxed text-muted-foreground">Просматривайте записи, добавляйте питомцев и регистрируйте их владельцев.</p>
          </div>
          <div className="flex gap-3">
            <div className="min-w-28 rounded-xl border border-border bg-card px-4 py-3">
              <p className="text-2xl font-semibold tabular-nums">{loading ? '—' : pets?.length ?? 0}</p>
              <p className="text-sm text-muted-foreground">Питомцы</p>
            </div>
            <div className="min-w-28 rounded-xl border border-border bg-card px-4 py-3">
              <p className="text-2xl font-semibold tabular-nums">{loading ? '—' : users?.length ?? 0}</p>
              <p className="text-sm text-muted-foreground">Владельцы</p>
            </div>
          </div>
        </section>

        {dataError && (
          <div role="alert" className="mb-6 rounded-xl border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm">
            <p className="font-medium">Не удалось получить данные от API</p>
            <p className="mt-1 text-muted-foreground">{errorText(dataError)}</p>
            <button className="mt-3 font-medium underline underline-offset-4" onClick={() => { void refreshPets(); void refreshUsers() }}>Повторить загрузку</button>
          </div>
        )}

        <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1.7fr)_minmax(19rem,0.8fr)]">
          <section className="overflow-hidden rounded-2xl border border-border bg-card">
            <div className="flex flex-col gap-4 border-b border-border px-5 py-5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
              <div>
                <h2 className="text-lg font-semibold">Питомцы</h2>
                <p className="mt-1 text-sm text-muted-foreground">Данные из реестра PostgreSQL</p>
              </div>
              <label className="sr-only" htmlFor="pet-search">Поиск по кличке или виду</label>
              <input id="pet-search" value={speciesFilter} onChange={(event) => setSpeciesFilter(event.target.value)} placeholder="Найти питомца…" className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none placeholder:text-muted-foreground focus-visible:ring-2 focus-visible:ring-ring sm:max-w-56" />
            </div>

            {loading && !pets ? (
              <div className="space-y-3 p-6" aria-label="Загрузка питомцев"><div className="h-12 animate-pulse rounded-lg bg-muted" /><div className="h-12 animate-pulse rounded-lg bg-muted" /><div className="h-12 animate-pulse rounded-lg bg-muted" /></div>
            ) : pets?.length ? (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[34rem] text-left text-sm">
                  <thead className="bg-muted/50 text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    <tr><th className="px-6 py-3">Питомец</th><th className="px-6 py-3">Вид</th><th className="px-6 py-3">Возраст</th><th className="px-6 py-3">Владелец</th></tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {visiblePets.map((pet) => {
                      const owner = users?.find((user) => user.id === pet.owner_id)
                      return <tr key={pet.id} className="transition-colors hover:bg-muted/40">
                        <td className="px-6 py-4"><span className="font-medium">{pet.name}</span><span className="mt-1 block text-xs text-muted-foreground">Добавлен {formatDate(pet.created_at)}</span></td>
                        <td className="px-6 py-4"><span className="rounded-full bg-secondary px-2.5 py-1 text-xs font-medium text-secondary-foreground">{pet.species}</span></td>
                        <td className="px-6 py-4 text-muted-foreground">{pet.age == null ? 'Не указан' : `${pet.age} лет`}</td>
                        <td className="px-6 py-4 text-muted-foreground">{owner?.login ?? (pet.owner_id == null ? 'Не назначен' : `#${pet.owner_id}`)}</td>
                      </tr>
                    })}
                    {!visiblePets.length && <tr><td colSpan={4} className="px-6 py-10 text-center text-muted-foreground">Ничего не найдено по этому запросу</td></tr>}
                  </tbody>
                </table>
              </div>
            ) : <div className="px-6 py-12 text-center"><p className="font-medium">Пока нет питомцев</p><p className="mt-1 text-sm text-muted-foreground">Добавьте первую запись с помощью формы.</p></div>}
          </section>

          <aside className="space-y-6">
            <section className="rounded-2xl border border-border bg-card p-5 sm:p-6">
              <div className="mb-5"><h2 className="text-lg font-semibold">Добавить питомца</h2><p className="mt-1 text-sm text-muted-foreground">Новая запись попадёт в общий реестр.</p></div>
              <form className="space-y-4" onSubmit={createPet}>
                <div className="space-y-1.5"><label htmlFor="pet-name" className="text-sm font-medium">Кличка</label><input id="pet-name" name="name" required minLength={1} maxLength={120} className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring" placeholder="Например, Ричи" /></div>
                <div className="space-y-1.5"><label htmlFor="pet-species" className="text-sm font-medium">Вид животного</label><input id="pet-species" name="species" required minLength={1} maxLength={80} className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring" placeholder="Например, собака" /></div>
                <div className="space-y-1.5"><label htmlFor="pet-age" className="text-sm font-medium">Возраст, лет <span className="font-normal text-muted-foreground">(необязательно)</span></label><input id="pet-age" name="age" type="number" min={0} step={1} className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring" placeholder="0" /></div>
                <button disabled={petSaving} className="inline-flex h-10 w-full items-center justify-center rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90 disabled:cursor-wait disabled:opacity-60">{petSaving ? 'Сохраняем…' : 'Добавить питомца'}</button>
                {petMessage && <p role="status" className="text-sm text-muted-foreground">{petMessage}</p>}
              </form>
            </section>

            <section className="rounded-2xl border border-border bg-card p-5 sm:p-6">
              <div className="mb-5"><h2 className="text-lg font-semibold">Владельцы</h2><p className="mt-1 text-sm text-muted-foreground">Зарегистрированные пользователи</p></div>
              {usersLoading && !users ? <div className="h-12 animate-pulse rounded-lg bg-muted" aria-label="Загрузка владельцев" /> : users?.length ? <ul className="mb-5 divide-y divide-border">{users.map((user) => <li key={user.id} className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"><span className="min-w-0"><span className="block truncate text-sm font-medium">{user.login}</span><span className="block truncate text-xs text-muted-foreground">{user.email}</span></span><span className="text-xs text-muted-foreground">#{user.id}</span></li>)}</ul> : <p className="mb-5 text-sm text-muted-foreground">Пользователей пока нет.</p>}
              <form className="space-y-3 border-t border-border pt-5" onSubmit={createUser}>
                <div className="space-y-1.5"><label htmlFor="user-login" className="text-sm font-medium">Логин</label><input id="user-login" name="login" required minLength={3} maxLength={64} pattern="[A-Za-z0-9_.-]+" className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring" placeholder="Например, anna.pet" /></div>
                <div className="space-y-1.5"><label htmlFor="user-email" className="text-sm font-medium">Email</label><input id="user-email" name="email" type="email" required maxLength={254} className="h-10 w-full rounded-lg border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring" placeholder="anna@example.com" /></div>
                <button disabled={userSaving} className="inline-flex h-10 w-full items-center justify-center rounded-lg border border-input bg-background px-4 text-sm font-medium transition-colors hover:bg-muted disabled:cursor-wait disabled:opacity-60">{userSaving ? 'Сохраняем…' : 'Зарегистрировать владельца'}</button>
                {userMessage && <p role="status" className="text-sm text-muted-foreground">{userMessage}</p>}
              </form>
            </section>
          </aside>
        </div>

        <footer className="mt-8 border-t border-border pt-5 text-center text-sm text-muted-foreground">Данные загружаются из API и сохраняются в PostgreSQL.</footer>
      </div>
    </main>
  )
}
