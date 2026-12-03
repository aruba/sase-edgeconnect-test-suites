import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_topology_delete_map
]
class TestTopologyDelMap(unittest.TestCase):
    """
    Delete the existing image file using 'Delete' link.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.topo = Topology()

    def test_topologyDelMap(self):
        menu = Menu()
        menu.open(self.topo.menu_nav[0],self.topo.menu_nav[1])
        
        self.step.genStep("Upload a new map first.")
        self.topo.be.icon(attr=self.topo.el['icon topo_settings_btn']).click(1)
        self.topo.be.text(ui_name=self.topo.el['text map_load']).click(1)
        map_l1 = self.topo.getUploadedMapsList()
        if map_l1 == []:
            self.new_map = [self.drive_data["maps"][0]]
            
            self.new_map_name = self.drive_data["maps"][0].split('/')[-1]
            self.topo.be.uploadfile(ui_name=self.topo.el['uploadfile map_image']).set(self.topo.path + self.new_map_name)
            time.sleep(3)
        else:
            self.new_map_name = map_l1[0]
        self.topo.be.button(ui_name=self.topo.el['button close'], section = self.topo.el['section mapsdialog']).click(1)
        assert_true(self.new_map_name in self.topo.getUploadedMapsList())

        self.step.genStep("Delete the new map.")
        self.topo.be.text(ui_name=self.topo.el['text map_load']).click(1)
        self.topo.delTopoMap(self.new_map_name)
        self.topo.be.button(ui_name=self.topo.el['button close'], section = self.topo.el['section mapsdialog']).click(1)
        
        self.step.genStep("Verify the map is deleted.")
        assert_true(self.new_map_name not in self.topo.getUploadedMapsList())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
