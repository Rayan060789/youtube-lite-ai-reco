
import React, { useEffect, useState } from 'react'
import { Feed } from './components/Feed'
import { SignIn } from './components/SignIn'
import { Upload } from './components/Upload'

export default function App() {
  const [userId, setUserId] = useState<number | null>(null)
  const [token, setToken] = useState<string | null>(null)

  return (
    <div style={{maxWidth: 900, margin: '2rem auto', fontFamily: 'system-ui'}}>
      <h1>YouTube‑Lite</h1>
      {!userId ? (
        <SignIn onSignedIn={(u,t)=>{setUserId(u); setToken(t)}} />
      ) : (
        <>
          <Upload userId={userId} token={token}/>
          <Feed userId={userId} />
        </>
      )}
    </div>
  )
}
