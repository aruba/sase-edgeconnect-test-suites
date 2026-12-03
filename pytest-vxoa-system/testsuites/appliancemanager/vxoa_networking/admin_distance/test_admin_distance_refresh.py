import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_refresh
]
class TestConfAdminDistanceRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    Verify the Refresh button work well
    author: llei
    """
    def init(self):
        self.page = ConfAdminDistance()

    def test_ConfAdminDistanceRefresh(self):
        self.vxoaTableRefreshTemp()

    def postData(self):
        username = genRandomChar(str_type = "alphabet",length=5)
        password = genRandomChar(str_type = "alphabet",length=5)
        postdata = {
              "ibgp": random.randint(20, 40),
              "sub_shared_bgp": random.randint(20, 40),
              "ebgp": random.randint(20, 40),
              "local": random.randint(20, 40),
              "sub_shared": random.randint(20, 40),
              "sub_shared_ospf": random.randint(20, 40),
              "ospf": random.randint(20, 40)
            }
        appliancePost(RestURL.ADMIN_DISTANCE,postdata)

    def getRest(self):
        self.tb_rst = self.page.parseRest(applianceGet(RestURL.ADMIN_DISTANCE))[0]

    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.ui_rep = self.table.data(columns = [self.page.el['table distance']])

    def restore(self):
        postdata = {
              "ibgp": 20,
              "sub_shared_bgp": 20,
              "ebgp": 20,
              "local": 20,
              "sub_shared": 20,
              "sub_shared_ospf": 20,
              "ospf": 20
            }
        appliancePost(RestURL.ADMIN_DISTANCE,postdata)



