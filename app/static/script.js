const api = {
  staff: '/staff',
  rooms: '/rooms',
  meetings: '/meetings',
  assignments: '/assignments',
  run: '/assignments/run'
};

let roomsCache = [];

function toast(msg){
  const el = document.createElement('div');
  el.className = 'position-fixed top-0 end-0 p-3';
  el.style.zIndex = 1080;
  el.innerHTML = `<div class="toast align-items-center text-bg-dark border-0 show">
    <div class="d-flex">
      <div class="toast-body">${msg}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>
  </div>`;
  document.body.appendChild(el);
  setTimeout(()=> el.remove(), 2200);
}

async function postJSON(url, data){
  const res = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data || {})
  });
  if(!res.ok){
    const t = await res.text();
    throw new Error(t || res.statusText);
  }
  return res.json();
}
async function putJSON(url, data){
  const res = await fetch(url, {
    method: 'PUT',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data || {})
  });
  if(!res.ok) throw new Error(await res.text());
  return res.json();
}
async function del(url){
  const res = await fetch(url, { method: 'DELETE' });
  if(!res.ok) throw new Error(await res.text());
  return res.json();
}
async function getJSON(url){
  const res = await fetch(url);
  if(!res.ok) throw new Error(await res.text());
  return res.json();
}

// Staff
async function refreshStaff(){
  const rows = await getJSON(api.staff);
  const tb = document.getElementById('staff-table');
  tb.innerHTML = rows.map(r=>`<tr>
    <td>${r.id}</td>
    <td>${r.name}</td>
    <td>${r.department||''}</td>
    <td>${r.active ? '✔️' : ''}</td>
    <td>
      <button class="btn btn-sm btn-outline-primary me-1" data-action="edit-staff" data-id="${r.id}">แก้ไข</button>
      <button class="btn btn-sm btn-outline-danger" data-action="delete-staff" data-id="${r.id}">ลบ</button>
    </td>
  </tr>`).join('');
}
async function addStaff(){
  const name = document.getElementById('staff-name').value.trim();
  if(!name){ toast('กรุณากรอกชื่อ'); return; }
  const department = document.getElementById('staff-dept').value.trim();
  const active = document.getElementById('staff-active').checked;
  await postJSON(api.staff, {name, department, active});
  document.getElementById('staff-name').value='';
  document.getElementById('staff-dept').value='';
  document.getElementById('staff-active').checked=true;
  toast('เพิ่มเจ้าหน้าที่แล้ว');
  await refreshStaff();
}

// Rooms
function updateRoomMeta(){
  const sel = document.getElementById('meet-room');
  const meta = document.getElementById('meet-room-meta');
  if(!sel || !meta) return;
  const roomId = parseInt(sel.value || '0', 10);
  const room = roomsCache.find(r => r.id === roomId);
  if(room){
    meta.textContent = `ชั้น: ${room.floor || '—'} , ฝ่าย: ${room.section || '—'}`;
  }else{
    meta.textContent = 'ชั้น: — , ฝ่าย: —';
  }
}

async function refreshRooms(){
  const rows = await getJSON(api.rooms);
  roomsCache = rows;
  const tb = document.getElementById('rooms-table');
  tb.innerHTML = rows.map(r=>`<tr>
    <td>${r.id}</td><td>${r.name}</td><td>${r.floor||''}</td><td>${r.section||''}</td>
    <td><button class="btn btn-sm btn-outline-primary" data-action="edit-room" data-id="${r.id}">แก้ไข</button></td>
  </tr>`).join('');
  const sel = document.getElementById('meet-room');
  sel.innerHTML = rows.map(r=>`<option value="${r.id}">${r.name}</option>`).join('');
  updateRoomMeta();
}
async function addRoom(){
  const name = document.getElementById('room-name').value.trim();
  if(!name){ toast('กรุณากรอกชื่อห้อง'); return; }
  const floor = document.getElementById('room-floor').value.trim();
  const section = document.getElementById('room-section').value.trim();
  try{
    await postJSON(api.rooms, {name, floor, section});
    document.getElementById('room-name').value='';
    document.getElementById('room-floor').value='';
    document.getElementById('room-section').value='';
    toast('เพิ่มห้องแล้ว');
    await refreshRooms();
    updateRoomMeta();
  }catch(e){
    toast('เพิ่มห้องไม่สำเร็จ: ' + e.message);
  }
}

// Meetings
async function refreshMeetings(){
  const rows = await getJSON(api.meetings);
  const tb = document.getElementById('meetings-table');
  tb.innerHTML = rows.map(r=>`<tr>
    <td>${r.id}</td>
    <td>${r.title}</td>
    <td>${r.date}</td>
    <td>${r.start_time}</td>
    <td>${r.end_time}</td>
    <td>${r.room_name}</td>
    <td>${r.room_floor || ''}</td>
    <td>
      <button class="btn btn-sm btn-outline-primary me-1" data-action="edit-meeting" data-id="${r.id}">แก้ไข</button>
      <button class="btn btn-sm btn-outline-danger" data-action="delete-meeting" data-id="${r.id}">ลบ</button>
    </td>
  </tr>`).join('');
}

// 24H selects
function fillTimeSelects() {
  const hhEls = [ 'meet-start-hh','meet-end-hh' ].map(id=>document.getElementById(id));
  const mmEls = [ 'meet-start-mm','meet-end-mm' ].map(id=>document.getElementById(id));

  for (const el of hhEls) {
    el.innerHTML = '';
    for (let h = 0; h <= 23; h++) {
      const opt = document.createElement('option');
      opt.value = String(h).padStart(2,'0');
      opt.textContent = String(h).padStart(2,'0');
      el.appendChild(opt);
    }
  }
  for (const el of mmEls) {
    el.innerHTML = '';
    for (let m = 0; m <= 59; m++) {
      const opt = document.createElement('option');
      opt.value = String(m).padStart(2,'0');
      opt.textContent = String(m).padStart(2,'0');
      el.appendChild(opt);
    }
  }
  document.getElementById('meet-start-hh').value = '09';
  document.getElementById('meet-start-mm').value = '00';
  document.getElementById('meet-end-hh').value   = '10';
  document.getElementById('meet-end-mm').value   = '00';
}

async function addMeeting(){
  const title = document.getElementById('meet-title').value.trim();
  const date  = document.getElementById('meet-date').value;

  const sh = document.getElementById('meet-start-hh').value;
  const sm = document.getElementById('meet-start-mm').value;
  const eh = document.getElementById('meet-end-hh').value;
  const em = document.getElementById('meet-end-mm').value;

  const start_time = `${sh}:${sm}:00`;
  const end_time   = `${eh}:${em}:00`;

  const room_id = parseInt(document.getElementById('meet-room').value, 10);
  if(!title || !date || !room_id){ toast('กรอกข้อมูลให้ครบ'); return; }

  if (`${sh}${sm}` >= `${eh}${em}`) {
    toast('เวลาเริ่มต้องน้อยกว่าเวลาสิ้นสุด');
    return;
  }

  await postJSON(api.meetings, {title, date, start_time, end_time, room_id});
  document.getElementById('meet-title').value='';
  toast('บันทึกตารางประชุมแล้ว');
  await refreshMeetings();
  updateRoomMeta();
}

// Assignments
function queryDates(){
  const df = document.getElementById('run-from').value;
  const dt = document.getElementById('run-to').value;
  const body = {};
  if(df) body.date_from = df;
  if(dt) body.date_to = dt;
  return body;
}
async function runAssignments(){
  const body = queryDates();
  const rows = await postJSON(api.run, body);
  toast(`จัดเวรสำเร็จ: ${rows.length} รายการ`);
  await refreshAssignments();
}
async function refreshAssignments(){
  const df = document.getElementById('run-from').value;
  const dt = document.getElementById('run-to').value;
  const params = new URLSearchParams();
  if(df) params.append('date_from', df);
  if(dt) params.append('date_to', dt);
  const rows = await getJSON(api.assignments + (params.toString()? ('?' + params.toString()):''));
  const tb = document.getElementById('assign-table');
  tb.innerHTML = rows.map(r=>`<tr>
    <td>${r.date}</td><td>${r.start_time}</td><td>${r.end_time}</td>
    <td>${r.room_name}</td><td>${r.room_floor || ''}</td>
    <td>${r.meeting_title}</td><td>${r.staff_name}</td>
  </tr>`).join('');
}

// events
document.addEventListener('DOMContentLoaded', async ()=>{
  document.getElementById('btn-add-staff').addEventListener('click', addStaff);
  document.getElementById('btn-refresh-staff').addEventListener('click', refreshStaff);
  document.getElementById('btn-add-room').addEventListener('click', addRoom);
  document.getElementById('btn-refresh-rooms').addEventListener('click', refreshRooms);
  document.getElementById('btn-add-meeting').addEventListener('click', addMeeting);
  document.getElementById('btn-refresh-meetings').addEventListener('click', refreshMeetings);
  document.getElementById('btn-run').addEventListener('click', runAssignments);
  document.getElementById('btn-refresh-assign').addEventListener('click', refreshAssignments);

  document.getElementById('meet-room').addEventListener('change', updateRoomMeta);

  // staff actions
  document.getElementById('staff-table').addEventListener('click', async (e)=>{
    const btn = e.target.closest('button[data-action]'); if(!btn) return;
    const id = btn.getAttribute('data-id');
    const action = btn.getAttribute('data-action');
    if(action === 'delete-staff'){
      if(!confirm('ยืนยันการลบเจ้าหน้าที่คนนี้?')) return;
      await del(`${api.staff}/${id}`);
      toast('ลบเรียบร้อย');
      await refreshStaff();
      return;
    }
    if(action === 'edit-staff'){
      const all = await getJSON(api.staff);
      const row = all.find(x => String(x.id) === String(id));
      if(!row){ toast('ไม่พบข้อมูล'); return; }
      const name = prompt('ชื่อ-นามสกุล', row.name); if(name===null) return;
      const department = prompt('แผนก/ฝ่าย', row.department || ''); if(department===null) return;
      const activeStr = prompt('Active (true/false)', String(row.active)); if(activeStr===null) return;
      const active = activeStr.toLowerCase() === 'true';
      await putJSON(`${api.staff}/${id}`, {name, department, active});
      toast('บันทึกการแก้ไขแล้ว');
      await refreshStaff();
    }
  });

  // room edit
  document.getElementById('rooms-table').addEventListener('click', async (e)=>{
    const btn = e.target.closest('button[data-action="edit-room"]'); if(!btn) return;
    const id = btn.getAttribute('data-id');
    const row = roomsCache.find(x => String(x.id) === String(id)) 
             || (await getJSON(api.rooms)).find(x => String(x.id) === String(id));
    if(!row){ toast('ไม่พบข้อมูลห้อง'); return; }
    const nameIn = prompt('ชื่อห้อง', row.name);       if(nameIn===null) return;
    const floorIn = prompt('ชั้น', row.floor || '');   if(floorIn===null) return;
    const sectionIn = prompt('ฝ่าย/แผนก', row.section || ''); if(sectionIn===null) return;
    const body = {};
    if(nameIn.trim()   !== '') body.name   = nameIn.trim();
    if(floorIn.trim()  !== '') body.floor  = floorIn.trim();
    if(sectionIn.trim()!== '') body.section= sectionIn.trim();
    await putJSON(`${api.rooms}/${id}`, body);
    toast('บันทึกการแก้ไขแล้ว');
    await refreshRooms();
    await refreshMeetings();
  });

  // ✅ เพิ่มส่วนนี้ต่อท้าย
  document.getElementById('meetings-table').addEventListener('click', async (e)=>{
    const btn = e.target.closest('button[data-action]'); if(!btn) return;
    const id = btn.getAttribute('data-id');
    const action = btn.getAttribute('data-action');

    if(action === 'delete-meeting'){
      if(!confirm('ยืนยันการลบตารางประชุมนี้?')) return;
      await del(`${api.meetings}/${id}`);
      toast('ลบตารางประชุมแล้ว');
      await refreshMeetings();
      await refreshAssignments();
      return;
    }

    if(action === 'edit-meeting'){
      const rows = await getJSON(api.meetings);
      const row = rows.find(x => String(x.id) === String(id));
      if(!row){ toast('ไม่พบข้อมูล'); return; }

      const title   = prompt('เรื่อง/หัวข้อ', row.title); if(title===null) return;
      const date    = prompt('วันที่ (YYYY-MM-DD)', row.date); if(date===null) return;

      const [sh, sm] = String(row.start_time).slice(0,5).split(':');
      const [eh, em] = String(row.end_time).slice(0,5).split(':');

      const newSh = prompt('ชั่วโมงเริ่ม (00-23)', sh); if(newSh===null) return;
      const newSm = prompt('นาทีเริ่ม (00-59)', sm);    if(newSm===null) return;
      const newEh = prompt('ชั่วโมงสิ้นสุด (00-23)', eh); if(newEh===null) return;
      const newEm = prompt('นาทีสิ้นสุด (00-59)', em);    if(newEm===null) return;

      const list = roomsCache.map(r=>`${r.id}:${r.name}`).join(', ');
      const roomStr = prompt(`room_id (เลือกจาก ${list})`, row.room_id); if(roomStr===null) return;
      const room_id = parseInt(roomStr, 10);

      const start_time = `${String(newSh).padStart(2,'0')}:${String(newSm).padStart(2,'0')}:00`;
      const end_time   = `${String(newEh).padStart(2,'0')}:${String(newEm).padStart(2,'0')}:00`;

      if (`${newSh}${newSm}` >= `${newEh}${newEm}`) {
        toast('เวลาเริ่มต้องน้อยกว่าเวลาสิ้นสุด');
        return;
      }

      await putJSON(`${api.meetings}/${id}`, { title, date, start_time, end_time, room_id });
      toast('บันทึกการแก้ไขแล้ว');
      await refreshMeetings();
      await refreshAssignments();
    }
  });

 // โหลดข้อมูลเริ่มต้น
  fillTimeSelects();
  await refreshStaff();
  await refreshRooms();
  await refreshMeetings();
  await refreshAssignments();
});