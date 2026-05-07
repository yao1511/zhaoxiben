// 批量替换 localhost:8080 为服务器 IP
const fs = require('fs');
const path = require('path');

const targetIP = '47.113.230.30:8080';
const filesToFix = [
    'pages/edit-profile/edit-profile.vue',
    'pages/write-diary/write-diary.vue',
    'pages/profile/profile.vue',
    'pages/diary-history/diary-history.vue',
    'pages/ai-assistant/ai-assistant.vue'
];

const basePath = 'd:\\python\\日记\\朝夕本';

filesToFix.forEach(file => {
    const filePath = path.join(basePath, file);
    if (fs.existsSync(filePath)) {
        let content = fs.readFileSync(filePath, 'utf-8');
        const originalContent = content;
        
        // 替换 localhost:8080
        content = content.replace(/http:\/\/localhost:8080/g, `http://${targetIP}`);
        
        if (content !== originalContent) {
            fs.writeFileSync(filePath, content, 'utf-8');
            console.log(`✅ 已修复: ${file}`);
        } else {
            console.log(`⏭️  无需修改: ${file}`);
        }
    } else {
        console.log(`❌ 文件不存在: ${file}`);
    }
});

console.log('\n🎉 修复完成！请在 HBuilderX 中重新编译小程序。');
