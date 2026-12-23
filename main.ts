import{readdirSync as R,readFileSync as F,writeFileSync as W,mkdirSync as M}from'node:fs';
let n=R('/input')[0],r=F('/input/'+n,'utf8').split('\n');r.pop();
let d=c=>c>='0'&&c<='9';
r.sort((A,B)=>{let a=A.split('\t')[1],b=B.split('\t')[1],i=0,j=0;
while(i<a.length&&j<b.length){let x=a[i],y=b[j];
if(d(x)&&d(y)){let p=i,q=j;while(p<a.length&&d(a[p]))p++;while(q<b.length&&d(b[q]))q++;
let u=a.slice(i,p).replace(/^0+/,''),v=b.slice(j,q).replace(/^0+/,'');
if(u.length-v.length)return u.length-v.length;if(u!=v)return u<v?-1:1;i=p;j=q}
else{if(x!=y)return x<y?-1:1;i++;j++}}
return(i<a.length?1:0)-(j<b.length?1:0)});
M('/output',{recursive:true});W('/output/'+n.replace(/\.in$/,'.out'),r.join('\n')+'\n');
