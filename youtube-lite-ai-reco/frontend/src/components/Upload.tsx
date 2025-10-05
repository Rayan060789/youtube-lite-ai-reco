
import React, { useState } from 'react'

export function Upload({userId, token}:{userId:number, token:string | null}){
  const [title,setTitle]=useState('Cats playing piano')
  const [description,setDescription]=useState('funny cats make music')
  const [tags,setTags]=useState('cats,music,piano')

  async function submit(){
    const r = await fetch('http://localhost:8000/videos?user_id='+userId, {
      method:'POST',
      headers:{'Content-Type':'application/json', 'Authorization': token?('Bearer '+token):undefined},
      body: JSON.stringify({title, description, tags: tags.split(',').map(s=>s.trim()).filter(Boolean)})
    })
    const j = await r.json()
    if(r.ok) alert('Uploaded: '+j.title)
    else alert(j.detail||'error')
  }

  return (
    <div aria-label="Upload video" role="form" style={{marginTop:16}}>
      <h3>Upload</h3>
      <label>Title <input value={title} onChange={e=>setTitle(e.target.value)} /></label>
      <label>Description <textarea value={description} onChange={e=>setDescription(e.target.value)} /></label>
      <label>Tags <input value={tags} onChange={e=>setTags(e.target.value)} placeholder="comma separated"/></label>
      <button onClick={submit}>Submit</button>
    </div>
  )
}
