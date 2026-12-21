import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PIL import Image,ImageDraw
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPoint,Qt
from PySide6.QtTest import QTest
import pytest
from fourth_wall.model import Scene,Pane
from fourth_wall.edit import Draft
from fourth_wall.editor import Editor
from fourth_wall.base_plan import calculate,BaseDialog
from fourth_wall.app import Studio,STYLE


@pytest.fixture(scope='session')
def qt():
    app=QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    app.setStyleSheet(STYLE)
    return app


@pytest.fixture
def scene():
    p=Pane('art')
    p.source=Image.new('RGBA',(400,600),'white')
    ImageDraw.Draw(p.source).rectangle((80,100,110,130),fill='black')
    return Scene(panes=[p,Pane('blank')])


def test_draft_strokes(scene):
    d=Draft(scene,0)
    original=d.ink.tobytes()
    d.remember()
    d.stroke((500,500),(750,750),.05)
    assert d.ink.getpixel((625,625))==255
    d.history(d.past,d.future)
    assert d.ink.tobytes()==original
    d.history(d.future,d.past)
    d.stroke((500,500),(750,750),.1,True)
    assert d.ink.getpixel((625,625))==0
    assert scene.panes[0].render(4,6,300).tobytes()==original


def test_overlay_and_roundtrip(scene,tmp_path):
    d=Draft(scene,0)
    new=Image.new('RGBA',(50,100),'black')
    item=d.overlay(new,'overlay')
    item.scale=.25
    item.x=.5
    expected=d.composed()
    assert expected.getbbox()!=d.ink.getbbox()
    d.merge()
    assert not d.overlays
    assert d.ink.tobytes()==expected.tobytes()
    d.history(d.past,d.future)
    assert len(d.overlays)==1
    assert d.overlays[0].x==.5
    result=d.result(scene.panes[0])
    assert result.render(4,6,300).tobytes()==expected.tobytes()
    scene.panes[0]=result
    path=tmp_path/'edit.wall'
    scene.save(path)
    assert Scene.load(path).panes[0].source.tobytes()==result.source.tobytes()


def test_plan():
    d=Scene()
    p=calculate(d)
    assert p.width==4.5
    assert p.depth==pytest.approx(2.885)
    assert p.centers[0]==pytest.approx(.3175)
    assert p.centers[-1]-p.centers[0]==pytest.approx(2.25)
    assert p.web==pytest.approx(.115)
    d.panes[1].visible=False
    assert calculate(d)==p


def test_overlap():
    d=Scene(gap=.005)
    assert calculate(d).web<0
    with pytest.raises(ValueError):
        calculate(d,-1)


def test_editor(qt,scene):
    editor=Editor(scene,0)
    editor.show()
    qt.processEvents()
    center=editor.canvas.box.center().toPoint()
    original=editor.draft.ink.tobytes()
    QTest.mousePress(editor.canvas,Qt.MouseButton.LeftButton,pos=center)
    QTest.mouseMove(editor.canvas,center+QPoint(40,40))
    QTest.mouseRelease(editor.canvas,Qt.MouseButton.LeftButton,pos=center+QPoint(40,40))
    assert editor.draft.ink.tobytes()!=original
    editor.travel(editor.draft.past,editor.draft.future)
    assert editor.draft.ink.tobytes()==original
    editor.draft.overlay(Image.new('RGBA',(10,10),'black'),'overlay')
    editor.sync_items()
    editor.fields['scale'].setValue(.5)
    assert editor.selected().scale==.5
    editor.mode.setCurrentText('Move overlay')
    QTest.mousePress(editor.canvas,Qt.MouseButton.LeftButton,pos=center)
    QTest.mouseMove(editor.canvas,center+QPoint(40,0))
    QTest.mouseRelease(editor.canvas,Qt.MouseButton.LeftButton,pos=center+QPoint(40,0))
    assert editor.selected().x>0
    editor.merge()
    assert not editor.draft.overlays
    editor.reject()
    assert scene.panes[0].render(4,6,300).tobytes()==original
    p=BaseDialog(scene)
    assert len(p.plan().centers)==2
    p.margin.setValue(.5)
    assert p.plan().width==5
    p.close()


def test_duplicate(qt):
    w=Studio()
    source=w.pane.source
    w.duplicate()
    assert len(w.scene.panes)==11
    assert w.pane.source is source
    assert w.pane.name.endswith('copy')
    w.change(True,'x',1)
    assert w.scene.panes[0].x==0
    w.undo_btn.click()
    w.undo_btn.click()
    assert len(w.scene.panes)==10
    w.dirty=False
    w.close()
