// gltf_validate.js — wrapper to invoke the gltf-validator npm module on a GLB file
// Usage: node gltf_validate.js <path-to-glb>
const fs = require('fs');
const validator = require('/home/z/.npm-global/lib/node_modules/gltf-validator');

const path = process.argv[2];
if (!path) {
    console.error('Usage: node gltf_validate.js <glb-file>');
    process.exit(2);
}

(async () => {
    try {
        const buf = fs.readFileSync(path);
        const result = await validator.validateBytes(new Uint8Array(buf), {
            uri: path,
            maxIssues: 50,
            ignoredIssues: [],
            overrideIssues: [],
        });
        const numErrors = (result.issues && result.issues.numErrors) || 0;
        const numWarnings = (result.issues && result.issues.numWarnings) || 0;
        console.log('VALIDATOR_REPORT');
        console.log('errors:', numErrors);
        console.log('warnings:', numWarnings);
        console.log('infos:', (result.issues && result.issues.numInfos) || 0);
        console.log('hints:', (result.issues && result.issues.numHints) || 0);
        if (result.issues && result.issues.messages) {
            for (const m of result.issues.messages.slice(0, 20)) {
                console.log('  [' + m.severity + '] ' + m.code + ': ' + m.message);
            }
        }
        process.exit(numErrors > 0 ? 1 : 0);
    } catch (e) {
        console.error('VALIDATOR_ERROR:', e.message);
        process.exit(3);
    }
})();
