
import React, { useEffect, useState } from 'react'

export function Feed({userId}:{userId:number}){
  const [items,setItems]=useState<{id:number,title:string,score:number}[]>([])

  useEffect(()=>{
    fetch('http://localhost:8000/feed/personalized?user_id='+userId)
      .then(r=>r.json()).then(setItems)
  },[userId])

  async function like(id:number){
    await fetch('http://localhost:8000/interactions', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({user_id:userId, video_id:id, kind:'like'})
    })
    const updated = await (await fetch('http://localhost:8000/feed/personalized?user_id='+userId)).json()
    setItems(updated)
  }

  return (
    <div aria-label="Personalized feed">
      <h3>Home</h3>
      {items.map(it=>(
        <div key={it.id} style={{display:'flex',alignItems:'center',justifyContent:'space-between',padding:8,border:'1px solid #ddd',borderRadius:8,margin:'8px 0'}}>
          <div>
            <div><strong>{it.title}</strong></div>
            <div style={{fontSize:12,opacity:.7}}>score {it.score}</div>
          </div>
          <div>
            <button onClick={()=>like(it.id)} aria-label={'like '+it.title}>Like</button>
          </div>
        </div>
      ))}
      {!items.length && <p>No items yet — upload a few videos and like one to seed your profile.</p>}
    </div>
  )
}
