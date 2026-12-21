"""Count saved XFCE launcher associations without running or logging any entry."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET


def inventory(root):
    tree=ET.parse(root/'xfconf/xfce-perchannel-xml/xfce4-panel.xml')
    def ids(node):
        values=[v.get('value','') for v in node.findall('value')]
        if not values or any(not v.isdecimal() for v in values):
            raise ValueError('missing panel IDs')
        return values
    panels=tree.find("property[@name='panels']")
    stats=dict(launchers=0,empty=0,missing=0,unresolved=0)
    for panel in ids(panels):
        for n in ids(panels.find(f"property[@name='panel-{panel}']/property[@name='plugin-ids']")):
            plugin=tree.find(f"property[@name='plugins']/property[@name='plugin-{n}']")
            if plugin is None:
                stats['unresolved']+=1
                continue
            if plugin.get('value')!='launcher':
                continue
            stats['launchers']+=1
            items=[v.get('value','') for v in plugin.findall("property[@name='items']/value")]
            if not any(items):
                stats['empty']+=1
            elif any(Path(i).name!=i or not i.endswith('.desktop') or
                     not (root/'panel'/f'launcher-{n}'/i).is_file() for i in items):
                stats['missing']+=1
    return stats


if __name__=='__main__':
    try:
        print(json.dumps(inventory(Path.home()/'.config/xfce4')))
    except (ET.ParseError,OSError,ValueError,AttributeError):
        print(json.dumps({'error':'unavailable'}))
