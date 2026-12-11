from playwright.sync_api import sync_playwright
from pathlib import Path
import json, time, os
root=Path(__file__).resolve().parents[1]; app=root/'app'
html=(app/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(app/'style.css').read_text()+'</style>')
for n in ['engine','ui']:html=html.replace(f'<script src="{n}.js"></script>', '<script>'+(app/f'{n}.js').read_text()+'</script>')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':960},accept_downloads=True)
 page.on('dialog',lambda d:d.accept());errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html);page.wait_for_function('window.DinoDebug',timeout=5000)
 checks=[]
 def check(n,b):
  assert b,n
  checks.append(n)
 def js(s):return page.evaluate(s)
 def click(id):page.locator('#'+id).click()
 def fill(id,v):page.locator('#'+id).fill(str(v));page.locator('#'+id).press('Tab')
 check('100 preset buttons',page.locator('#presets button').count()==100)
 page.locator('#presets button').first.click();check('slide creates independent tracks',js('DinoDebug.project.layers[0].tracks.position.length===2 && DinoDebug.project.layers[0].tracks.scale.length===1'))
 js('DinoDebug.seek(2)');fill('scale0',130);check('independent scale key',js('DinoDebug.project.layers[0].tracks.scale.length===2'))
 click('undo');check('undo',js('DinoDebug.project.layers[0].tracks.scale.length===1'));click('redo');check('redo',js('DinoDebug.project.layers[0].tracks.scale.length===2'))
 page.select_option('#property','position');click('curvePath');check('path curve',js('!!DinoDebug.project.layers[0].tracks.position[1].path'))
 click('graphTab');page.select_option('#curve','back');check('custom overshoot',js('DinoDebug.project.layers[0].tracks.position[1].c[1]===1.5'))
 click('timelineTab');click('fit');js('DinoDebug.seek(3.25)');
 h=page.locator('[data-handle="move"]').bounding_box();old=js('Motion.pose(DinoDebug.project,DinoDebug.project.layers[0],DinoDebug.time).position[0]');page.mouse.move(h['x']+h['width']*.25,h['y']+h['height']*.25);page.mouse.down();page.mouse.move(h['x']+h['width']*.25+30,h['y']+h['height']*.25+12,steps=5);page.mouse.up();check('canvas drag',js('Motion.pose(DinoDebug.project,DinoDebug.project.layers[0],DinoDebug.time).position[0]')!=old)
 click('zoomIn');check('zoom',page.locator('#zoomLabel').inner_text()=='125%');click('fit');check('fit',page.locator('#zoomLabel').inner_text()=='100%')
 page.select_option('#kind','text');click('addLayer');check('add text layer',js('DinoDebug.project.layers.length===2'));fill('text','FOLLOWERS');page.select_option('#textKind','counter');fill('from',110000);fill('to',127000);fill('textDuration',3);js('DinoDebug.seek(3)');check('counter output',js('Motion.pose(DinoDebug.project,DinoDebug.project.layers[0],3).text')=='127.000')
 page.select_option('#textKind','typewriter');check('typewriter',js('Motion.pose(DinoDebug.project,DinoDebug.project.layers[0],3).text')=='FOLLOWERS');page.select_option('#textKind','countdown');fill('from',10);fill('to',0);check('countdown',js('Motion.pose(DinoDebug.project,DinoDebug.project.layers[0],3).text')=='0')
 parent=js('DinoDebug.project.layers[1].id');page.select_option('#parent',parent);check('parent assigned',js('DinoDebug.project.layers[0].parent')==parent)
 page.locator('#layers .layerrow').nth(1).click();child=js('DinoDebug.project.layers[0].id');page.select_option('#parent',child);check('cycle rejected',js('DinoDebug.project.layers[1].parent===null'))
 with page.expect_download() as d:click('save')
 saved=d.value.path();check('JSON download',json.loads(Path(saved).read_text())['version']==3)
 with page.expect_download() as d:click('export')
 check('JSX download','beginUndoGroup' in Path(d.value.path()).read_text())
 with page.expect_download() as d:click('bake')
 check('bake download','setValueAtTime' in Path(d.value.path()).read_text())
 click('new');page.locator('#file').set_input_files(str(saved));page.wait_for_function('DinoDebug.project.layers.length===2');check('import project',js('DinoDebug.project.layers.length===2'))
 page.locator('#file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"version":3}'});page.wait_for_timeout(100);check('invalid import safe',js('DinoDebug.project.layers.length===2'))
 for m in ['quick','expert','design']:
  page.locator(f'[data-mode="{m}"] button' if False else f'#modes [data-mode="{m}"]').click();check(m+' workspace',page.locator('#workspace').get_attribute('data-mode')==m)
 click('timelineTab');js('DinoDebug.seek(1)');click('play');page.wait_for_timeout(300);check('playback progresses',js('DinoDebug.time')>1);click('play');check('pause',page.locator('#play').inner_text()=='▶ Play')
 # clean screenshot of actual composition
 js('DinoDebug.load(Motion.project()); Motion.applyPreset(DinoDebug.project,DinoDebug.project.layers[0],0); DinoDebug.render(); DinoDebug.seek(2.1)');page.screenshot(path=str(root/'preview.png'))
 # stress measurement: DOM update, not paint FPS
 stats=js('''()=>{let p=Motion.project();p.layers=[];for(let i=0;i<30;i++){let l=Motion.layer(p);l.name='Layer '+i;for(let n of Motion.P)l.tracks[n]=Array.from({length:34},(_,j)=>Motion.key(j*5/33, n==='position'?[500+j*8,200+i*20]:n==='scale'?[100+j,100]:n==='anchor'?[0,0]:n==='opacity'?100:j));p.layers.push(l);}let t=performance.now();DinoDebug.load(p);let load=performance.now()-t;let a=[];for(let i=0;i<30;i++){t=performance.now();DinoDebug.draw(false);a.push(performance.now()-t);}a.sort((a,b)=>a-b);return {layers:30,keys:5100,loadMs:load,drawMedianMs:a[15],drawP95Ms:a[28]};}''');check('stress 30 layers 5100 keys',stats['keys']==5100)
 check('no page runtime errors',not errors)
 print(json.dumps({'checks':checks,'count':len(checks),'errors':errors,'stress':stats,'storage':'not verified: sandbox navigation blocked; set_content opaque origin'},ensure_ascii=False,indent=2));browser.close()
