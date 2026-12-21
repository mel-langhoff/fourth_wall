import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import json
import zipfile
import pytest
from PIL import Image, ImageDraw
from PySide6.QtCore import Qt,QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from fourth_wall.app import Studio, STYLE
from fourth_wall.model import Pane, Scene
from fourth_wall.export import export, stencil


@pytest.fixture(scope='session')
def qt():
    app = QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    app.setStyleSheet(STYLE)
    return app


@pytest.fixture
def design():
    d=Scene(panes=[Pane('one'),Pane('two',False)])
    img=Image.new('RGBA',(400,600),'white')
    ImageDraw.Draw(img).rectangle((25,40,74,79),fill='black')
    d.panes[0].source=img
    return d


def test_dimensions():
    assert Scene().depth==2.375
    assert Scene(panes=[Pane('only')]).depth==.125


def test_translate(design):
    p=design.panes[0]
    p.x=1
    assert p.render(4,6,100).getbbox()==(125,40,175,80)


def test_flip(design):
    p=design.panes[0]
    p.mirror=True
    assert p.render(4,6,100).getbbox()==(325,40,375,80)


def test_alpha():
    p=Pane('transparent')
    p.source=Image.new('RGBA',(5,5),(0,0,0,0))
    assert p.mask().getbbox() is None
    p.invert=True
    assert p.mask().getbbox() is None


def test_round_trip(design,tmp_path):
    file=tmp_path/'α.wall'
    design.panes[0].angle=15
    design.save(file)
    result=Scene.load(file)
    assert result==design
    assert result.panes[0].source.tobytes()==design.panes[0].source.tobytes()
    assert result.panes[1].source is None


@pytest.mark.parametrize('key,bad',[('width',0),('led','white'),('gap',-1),('panes',[])])
def test_corrupt(key,bad,tmp_path):
    file=tmp_path/'bad.wall'
    with zipfile.ZipFile(file,'w') as z:
        z.writestr('project.json',json.dumps({'version':1,'panes':[{'name':'good'}],key:bad}))
    with pytest.raises(ValueError):
        Scene.load(file)


def test_output(design,tmp_path,qt):
    folder=export(design,tmp_path/'proof')
    assert len(list(folder.glob('*.png')))==1
    with Image.open(folder/'pane-01.png') as im:
        assert im.size==(1200,1800) and im.mode=='1'
        assert im.getpixel((100,150))==0
        assert abs(im.info['dpi'][0]-300)<.1
    assert (folder/'templates.pdf').read_bytes().startswith(b'%PDF')
    with pytest.raises(FileExistsError):
        export(design,folder)


def test_hidden(design,tmp_path):
    design.panes[0].visible=False
    with pytest.raises(ValueError):
        export(design,tmp_path/'hidden')


def test_window(qt,tmp_path,design):
    w=Studio()
    w.show()
    qt.processEvents()
    assert w.list.count()==10
    assert all(p.mask().getbbox() for p in w.scene.panes)
    first=w.view.grab().toImage()
    w.explode.click()
    assert w.view.grab().toImage()!=first and w.scene.depth==2.375
    w.solo.click()
    assert w.view.solo
    w.list.setCurrentRow(2)
    assert w.pane.name=='Golden bloom'
    w.add()
    assert w.list.count()==11
    w.undo_btn.click()
    assert w.list.count()==10
    w.redo_btn.click()
    assert w.list.count()==11
    w.remove()
    w.shift(-1)
    w.list.item(0).setCheckState(Qt.CheckState.Unchecked)
    assert not w.scene.panes[0].visible
    w.list.setCurrentRow(1)
    file=tmp_path/'test.png'
    design.panes[0].source.save(file)
    w.import_files([str(file)])
    assert w.pane.name=='test'
    w.front()
    w.edit.click()
    QTest.mousePress(w.view,Qt.MouseButton.LeftButton,pos=QPoint(100,100))
    QTest.mouseMove(w.view,QPoint(120,120))
    QTest.mouseRelease(w.view,Qt.MouseButton.LeftButton,pos=QPoint(120,120))
    assert w.pane.x>0 and w.pane.y>0
    w.path=tmp_path/'demo.wall'
    assert w.save()
    assert Scene.load(w.path).panes[1].name=='test'
    w.close()
