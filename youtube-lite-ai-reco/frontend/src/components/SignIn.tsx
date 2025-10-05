
import React, { useState } from 'react'

export function SignIn({onSignedIn}:{onSignedIn:(u:number,t:string)=>void}){
  const [email,setEmail]=useState('a@b.com')
  const [password,setPassword]=useState('x')
  const [mode,setMode]=useState<'signup'|'login'>('signup')

  async function submit(){
    const url = mode==='signup'? '/auth/signup':'/auth/login'
    const r = await fetch('http://localhost:8000'+url, {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({email,password})
    })
    const j = await r.json()
    if(r.ok){
      const token = j.token || 'demo'
      const userId = j.user_id || j.id
      onSignedIn(userId, token)
    }else{
      alert(j.detail||'error')
    }
  }

  return (
    <div aria-label="Sign in" role="form">
      <div style={{display:'flex', gap:8}}>
        <button onClick={()=>setMode('signup')} aria-pressed={mode==='signup'}>Sign up</button>
        <button onClick={()=>setMode('login')} aria-pressed={mode==='login'}>Log in</button>
      </div>
      <label>Email <input value={email} onChange={e=>setEmail(e.target.value)} /></label>
      <label>Password <input type="password" value={password} onChange={e=>setPassword(e.target.value)} /></label>
      <button onClick={submit}>Continue</button>
    </div>
  )
}
