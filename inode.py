#!/usr/bin/env python3
"""Inode-based filesystem simulation."""
import sys, time
class Inode:
    _next=1
    def __init__(self,is_dir=False):
        self.ino=Inode._next; Inode._next+=1
        self.is_dir=is_dir; self.size=0; self.blocks=[]
        self.created=self.modified=time.time()
        self.entries={} if is_dir else None
class FileSystem:
    def __init__(self,block_size=4096,num_blocks=1024):
        self.bs=block_size; self.free=list(range(num_blocks))
        self.root=Inode(True); self.root.entries={'.':self.root,'..':self.root}
    def _resolve(self,path):
        parts=[p for p in path.split('/') if p]; node=self.root
        for p in parts:
            if not node.is_dir: return None
            if p not in node.entries: return None
            node=node.entries[p]
        return node
    def mkdir(self,path):
        parent=self._resolve('/'.join(path.split('/')[:-1]) or '/')
        name=path.split('/')[-1]; d=Inode(True)
        d.entries={'.':d,'..':parent}; parent.entries[name]=d
    def create(self,path,size=0):
        parent=self._resolve('/'.join(path.split('/')[:-1]) or '/')
        name=path.split('/')[-1]; f=Inode()
        nblocks=(size+self.bs-1)//self.bs
        f.blocks=self.free[:nblocks]; self.free=self.free[nblocks:]; f.size=size
        parent.entries[name]=f
    def ls(self,path='/'):
        d=self._resolve(path)
        if not d or not d.is_dir: return []
        return [(n,e.ino,'d' if e.is_dir else 'f',e.size) for n,e in d.entries.items() if n not in ('.','..')  ]
    def stat(self,path):
        n=self._resolve(path)
        if n: print(f"  ino={n.ino} {'dir' if n.is_dir else 'file'} size={n.size} blocks={len(n.blocks)}")
fs=FileSystem()
fs.mkdir('/home'); fs.mkdir('/home/rogue'); fs.create('/home/rogue/hello.py',1500)
fs.create('/home/rogue/data.csv',50000)
print("ls /home/rogue:")
for name,ino,typ,size in fs.ls('/home/rogue'):
    print(f"  {typ} {name:20s} ino={ino} size={size}")
print(f"\nFree blocks: {len(fs.free)}/1024")
