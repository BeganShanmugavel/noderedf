import { useState } from 'react'

export function useApiState(initial = null) {
  const [data, setData] = useState(initial)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const execute = async (fn) => {
    try {
      setLoading(true)
      setError('')
      const result = await fn()
      setData(result)
      return result
    } catch (err) {
      setError(err.message)
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { data, setData, loading, error, setError, execute }
}
