import pytest
from api.common.gms_dependency import *
import logging

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_link_display_limit
]
class TestLinkDisplayLimit(unittest.TestCase):
    """
    According to the number of "Link Display Limit", verify that the number of link is displayed correctly in the topology.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_linkDisplayLimit(self):
        tree = DynaTree()
        appname = tree.getAppliances()
        appliancenum = len(appname)
        topology = Topology()
        menu = Menu()
        menu.open(topology.menu_nav[0],topology.menu_nav[1])
        topology.openSettingsContainer()
        max_link_nmu = (lambda x: x*(x-1)/2)(appliancenum)
        link_limit_formula = lambda x: max_link_nmu-x*(x-1)/2
        if topology.getLinkNum() == max_link_nmu:
            self.step.genInfo("There are %s appliance(s) in the topology, the maximum of link: %s." % (appliancenum, max_link_nmu))
            for i in range(0, appliancenum+1):
                if i == 0:
                    self.step.genStep("All appliances are not selected in the tree.")
                    selected_link_nmu = link_limit_formula(0)
                else:
                    self.step.genStep("Select appliance(%s) in the tree." % appname[i-1])
                    tree.select(appname[i-1])
                    selected_link_nmu = link_limit_formula(appliancenum-i)
                for j in range(0, max_link_nmu+2):
                    self.step.genStep("Set 'Link Display Limit' value as %s" % j)
                    topology.setLinkLimit(j)
                    self.step.genStep("Verify that the number of link is displayed correctly in the topology.")
                    link_num = topology.getLinkNum()
                    self.step.genInfo("The number of appliances are selected: %s." % i)
                    if j < selected_link_nmu:
                        assert_equal(link_num, 0)
                    elif j < max_link_nmu:
                        assert_equal(link_num, selected_link_nmu)
                    else:
                        assert_equal(link_num, max_link_nmu)
        else:
            self.step.genWarning("The topology is not full mesh network. This testcase support full mesh network only. The test will be aborted...")

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
