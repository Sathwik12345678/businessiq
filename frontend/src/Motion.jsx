import {createContext, useContext, useEffect, useState} from 'react';
import './motion.css';

const MotionContext=createContext({paused:false,togglePaused:()=>{}});
export const useMotion=()=>useContext(MotionContext);

// Animate only when content enters the viewport. Content is visible by default,
// so interrupted animations, focus, and unsupported APIs never hide controls.
const targets=[
  '.biq-hero-copy > *', '.biq-hero-art', '.biq-capabilities > *',
  '.biq-section-heading > *', '.biq-tabs', '.biq-story-art', '.biq-story-copy',
  '.biq-workflow > div:first-child', '.biq-steps article',
  '.biq-principles > div:first-child', '.biq-principle-grid article',
  '.biq-faq > div:first-child', '.biq-faq details', '.biq-cta', '.biq-footer',
  '.page-heading', '.demo-notice', '.filters', '.kpi', '.card', '.empty',
  '.message', '.notice', '.error', '.table-wrap tbody tr:nth-child(-n+10)'
].join(',');

export function MotionProvider({children}){
  const [paused,setPaused]=useState(()=>{try{return localStorage.getItem('biq-motion')==='paused'}catch{return false}});
  const [reduced,setReduced]=useState(()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  useEffect(()=>{
    const media=window.matchMedia('(prefers-reduced-motion: reduce)');
    const change=()=>setReduced(media.matches);
    media.addEventListener('change',change);
    return()=>media.removeEventListener('change',change);
  },[]);
  useEffect(()=>{
    const off=paused||reduced;
    document.documentElement.dataset.motion=off?'off':'on';
    try{localStorage.setItem('biq-motion',paused?'paused':'enabled')}catch{}
    if(off||!window.IntersectionObserver||!Element.prototype.animate)return;
    const root=document.getElementById('root'),seen=new WeakSet(),pending=new Set(),animations=new Map();
    const observer=new IntersectionObserver(entries=>{
      let stagger=0;
      entries.forEach(entry=>{
        if(!entry.isIntersecting)return;
        const el=entry.target;
        observer.unobserve(el);pending.delete(el);
        if(!el.isConnected||el.contains(document.activeElement))return;
        // Don't nest card and table entrances: rows get a short fade only.
        const row=el.tagName==='TR';
        const animation=el.animate([
          {opacity:0,transform:row?'none':'translateY(20px)'},
          {opacity:1,transform:row?'none':'translateY(0)'}
        ],{duration:row?280:650,delay:Math.min(stagger++*45,180),easing:'cubic-bezier(.16,1,.3,1)',fill:'backwards'});
        animations.set(el,animation);
        animation.onfinish=animation.oncancel=()=>animations.delete(el);
      });
    },{threshold:0,rootMargin:'0px 0px -24px 0px'});
    function register(node){
      if(!(node instanceof Element))return;
      const list=[...(node.matches(targets)?[node]:[]),...node.querySelectorAll(targets)];
      list.forEach(el=>{if(seen.has(el))return;seen.add(el);pending.add(el);observer.observe(el)});
    }
    register(root);
    const mutations=new MutationObserver(records=>{
      records.forEach(record=>record.addedNodes.forEach(register));
      pending.forEach(el=>{if(!el.isConnected){observer.unobserve(el);pending.delete(el)}});
      animations.forEach((animation,el)=>{if(!el.isConnected)animation.cancel()});
    });
    mutations.observe(root,{childList:true,subtree:true});
    const revealFocused=event=>animations.forEach((animation,el)=>{if(el.contains(event.target))animation.cancel()});
    root.addEventListener('focusin',revealFocused);
    return()=>{observer.disconnect();mutations.disconnect();animations.forEach(animation=>animation.cancel());root.removeEventListener('focusin',revealFocused)};
  },[paused,reduced]);
  return <MotionContext.Provider value={{paused:paused||reduced,reduced,togglePaused:()=>setPaused(value=>!value)}}>{children}</MotionContext.Provider>;
}
