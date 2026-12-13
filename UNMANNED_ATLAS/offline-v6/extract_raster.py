"""Extract just the known V5 rendering function for the optional video build."""
from pathlib import Path
from hashlib import sha256

page=Path("source/Atlas_1000_V5/index.html").read_text(encoding="utf-8")
start=page.index('const Raster=(()=>')
end=page.index('module.exports=Raster\n',start)+len('module.exports=Raster\n')
data=page[start:end].encode()
if sha256(data).hexdigest()!='a57f473ef776802c97cfcafada2181b70bf257d377a8c19a505f85376032c434':
    raise ValueError("Unrecognized version of the V5 renderer")
Path("raster.cjs").write_bytes(data)
