import pytest
from random import randrange
import time
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_topology_upload_map
]
class TestTopologyUploadMap(unittest.TestCase):
    """
    Upload a new map image using 'Upload' link under setting icon in Topology tab 
    author:xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.topo =  Topology()
        menu = Menu()
        menu.open(self.topo.menu_nav[0],self.topo.menu_nav[1])

    def test_topologyUploadMap(self):
        self.step.genStep("Delete maps already uploaded")

        self.topo.be.icon(attr=self.topo.el['icon topo_settings_btn']).click(1)
        self.topo.be.text(ui_name=self.topo.el['text map_load']).click(1)
        if self.topo.tb.data():
            for m in self.topo.tb.data('', False):
                self.topo.delTopoMap(m[0])

        self.step.genStep("Upload maps")
        maps = self.drive_data["maps"]
        mapnames = sorted([fullname.split("/")[-1] for fullname in maps])

        for m in mapnames:
            self.topo.be.uploadfile(ui_name=self.topo.el['uploadfile map_image']).set(self.topo.path + m)
            time.sleep(2)
        self.topo.be.button(ui_name=self.topo.el['button close'], section = self.topo.el['section mapsdialog']).click(1)
        self.step.genStep("Verify that all maps uploaded are shown in select element")
        uploadedmaps = sorted(self.topo.getUploadedMapsList())
        assert_equal(mapnames, uploadedmaps)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
