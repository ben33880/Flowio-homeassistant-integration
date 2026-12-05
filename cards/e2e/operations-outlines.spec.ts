import{test,expect}from'@playwright/test';
for(const width of [390,1400])test(`titres dans les cadres et switches alignés à ${width}px`,async({page})=>{
  await page.setViewportSize({width,height:1800});
  await page.goto('/demo/');
  const card=page.locator('flowio-pool-card');
  await expect(card.locator('h2')).toBeVisible();
  await page.evaluate(()=>{const d=(window as any).demo;d.config.display.equipment=['filtration','ph_pump','disinfection_pump','heater','lighting','robot','filling','electrolyzer'];if(window.innerWidth>1200)document.querySelector('main')!.style.maxWidth='none';d.apply();});
  const equipment=card.locator('.equipment-grid'),modes=card.locator('flowio-modes .modes-content');
  await expect(card.locator('.operations-pane')).toHaveCSS('border-top-width','0px');
  await expect(card.locator('.dashboard-top')).toHaveCSS('gap','18px');
  for(const [frame,heading,rows]of [
    [card.locator('.equipment-content'),card.locator('.equipment-pane .section-heading'),equipment.locator('.control')],
    [modes,card.locator('flowio-modes .heading'),modes.locator('.mode-list>.mode-row')]
  ]as const){
    await expect(frame).toHaveCSS('border-top-width','1px');
    await expect(frame).toHaveCSS('border-radius','12px');
    const f=(await frame.boundingBox())!,h=(await heading.boundingBox())!;
    expect(h.y).toBeGreaterThanOrEqual(f.y);
    expect(h.y+h.height).toBeLessThanOrEqual(f.y+f.height);
    const groups:Array<{left:number;switches:number[]}>=[];
    expect(await rows.count()).toBeGreaterThan(2);
    for(const row of await rows.all()){
      const r=(await row.boundingBox())!,s=(await row.locator('ha-switch').boundingBox())!;
      expect(r.x).toBeGreaterThanOrEqual(f.x);
      expect(r.x+r.width).toBeLessThanOrEqual(f.x+f.width+1);
      expect(s.x+s.width).toBeLessThanOrEqual(r.x+r.width+1);
      let group=groups.find(g=>Math.abs(g.left-r.x)<=1);
      if(!group){group={left:r.x,switches:[]};groups.push(group);}
      group.switches.push(s.x);
    }
    expect(groups.length).toBeGreaterThanOrEqual(1);
    expect(groups.length).toBeLessThanOrEqual(2);
    for(const group of groups)expect(Math.max(...group.switches)-Math.min(...group.switches)).toBeLessThanOrEqual(1);
  }
  expect(await card.locator('.body').evaluate(el=>el.scrollWidth>el.clientWidth)).toBe(false);
});
