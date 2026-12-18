export function Status({ message, error = false }: { message: string; error?: boolean }) {
  return (
    <p role={error ? 'alert' : 'status'} className={error ? 'error' : 'status'}>
      {message}
    </p>
  )
}
