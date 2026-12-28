import re,subprocess
s=open('index.html').read()
m=[x for x in re.finditer(r'<script>(.*?)</script>',s,re.S)][-1]
js=m.group(1).replace("window.G={S,","\n// prettier-ignore\nwindow.G={S,",1)
open('/tmp/g.js','w').write(js)
r=subprocess.run(['npx','prettier','--print-width','150','--no-semi' if 0 else '--single-quote','/tmp/g.js'],capture_output=True,text=True)
print(r.stderr[:500]);o=r.stdout
open('index_fmt.html','w').write(s[:m.start(1)]+"\n"+o+s[m.end(1):])
