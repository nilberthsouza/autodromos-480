s=open('index.html',encoding='utf8').read()
t=open('test/three.min.js',encoding='utf8').read()
tag='<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
open('test/inline.html','w',encoding='utf8').write(s.replace(tag,'<script>'+t+'</script>'))
