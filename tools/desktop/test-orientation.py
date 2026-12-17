from pathlib import Path
import runpy
import tempfile

api=runpy.run_path(str(Path(__file__).with_name('j210-orientation.py')))
state=api['Stable']()
for xyz,target in [((0,1,0),'normal'),((1,0,0),'right'),((0,-1,0),'inverted'),((-1,0,0),'left')]:
    for _ in range(3):
        assert state.feed(xyz) is None
    assert state.feed(xyz)==target
    assert state.feed(xyz) is None
    for noise in [(0,0,0),(1,1,0),(1,0,4),(float('nan'),0,0)]:
        assert api['direction'](*noise) is None
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    d=root/'iio:device3'
    d.mkdir()
    (d/'name').write_text('other')
    assert not api['find'](root)
    (d/'name').write_text('apple-aop-accel')
    assert not api['find'](root)
    for axis in 'xyz':
        (d/f'in_accel_{axis}_raw').write_text('0')
    assert len(api['find'](root))==3
print('PASS four directions, hysteresis, flat/diagonal and IIO discovery')
