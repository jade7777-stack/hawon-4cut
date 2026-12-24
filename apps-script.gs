/**
 * 하원초 졸업 네컷 · 구글 Apps Script
 * script.google.com > 새 프로젝트 에 이 내용을 통째로 붙여 넣고
 * 배포 > 새 배포 > 웹 앱 (실행: 나, 액세스: 모든 사용자) 로 배포하세요.
 *
 * 완성된 네컷이 내 구글 드라이브 '하원초 졸업 네컷 2026' 폴더에 쌓이고,
 * '링크가 있는 모든 사용자 보기'로 공유되어 QR로 받을 수 있게 됩니다.
 * 졸업식이 끝나고 몇 주 뒤 폴더 공유를 끄거나 지우면 됩니다.
 */
const FOLDER_NAME = '하원초 졸업 네컷 2026';
const MAX_BYTES = 8 * 1024 * 1024;

function folder_() {
  const it = DriveApp.getFoldersByName(FOLDER_NAME);
  return it.hasNext() ? it.next() : DriveApp.createFolder(FOLDER_NAME);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  return json_({ ok: true, app: 'hawon-4cut' });
}

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false, error: 'bad json' }); }
  const bytes = Utilities.base64Decode(String(d.image || ''));
  if (!bytes.length || bytes.length > MAX_BYTES) return json_({ ok: false, error: 'bad image' });
  if (!(bytes[0] === -1 && bytes[1] === -40)) return json_({ ok: false, error: 'not jpeg' }); // JPEG만 받기
  const name = String(d.name || 'hawon-4cut.jpg').replace(/[^\w가-힣.\-]/g, '_').slice(0, 80);
  const file = folder_().createFile(Utilities.newBlob(bytes, 'image/jpeg', name));
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return json_({ ok: true, id: file.getId(), url: 'https://drive.google.com/file/d/' + file.getId() + '/view' });
}
