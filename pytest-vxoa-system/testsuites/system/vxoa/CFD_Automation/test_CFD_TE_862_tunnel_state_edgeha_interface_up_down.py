import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsdatabase import setGeoLocation
from api.common.cli_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_862_tunnel_state_edgeha_interface_up_down
]
class TestTunnelStateEdgeHAInterfaceUpDown(SystemVxoaTemp, TestCase):
    """
    VXOA-61346:Test case for CFD VXOA 55385
    author: jkumar
    Supported version: VXOA <redacted-ip>
    Feature: Edge HA
    Description : When the edge ha interface is made admin down followed by admin up, tunnels are not up , requires reboot to restore tunnels
    steps:
     1)Bring the edge HA between ecva/b.
     2) check for the neighbor, tunnel and ip routes.
     3)shutdown the edge HA on the ecva.
     4) check for the neighbor, tunnel and ip routes are doen/not present.
     5) on shutdown the edge HA and verfiy the step 2.

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.drive_data_VXOA = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.HA_appliances = self.drive_data_VXOA['HA_appliances']
        self.traffic_endpoints = self.drive_data_VXOA['traffic_endpoints']
        #self.sps = map(lambda x: ApMgmGlobals.getApplianceByIndex(x), self.HA_appliances)


    def check_status_of_show_neighbour_ip_route(self):
        for sps in self.sps[:2]:
            self.step.genInfo("show_neighbor-%s" % sps['name'])
            show_neighbor = self.spsession[sps['name']].execute("show neighbor")
            self.step.genInfo(re.findall("169.254.",show_neighbor))
            assert_true(len(re.findall("169.254.",show_neighbor))>=2)
            tunnel_summary =self.spsession[sps['name']].execute("show tunnel summary")
            assert_true("Down" not in tunnel_summary)
            applianceCliToShell(self.spsession[sps['name']])
            self.step.genInfo("show_ip_route-%s" % sps['name'])
            show_ip_route = self.spsession[sps['name']].execute("ip route show table 999")
            self.step.genInfo(re.findall("169.254.", show_ip_route))
            assert_true(len(re.findall("169.254.",  show_ip_route)) >= 2)
            applianceShellToCli(self.spsession[sps['name']])

    def check_status_of_show_neighbour_ip_route_ha_int_down(self):
        self.step.genStep("interface lan1 shutdown")
        self.spsession[self.sps[0]['name']].execute("interface lan1 shutdown")
        time.sleep(150)

        for sps in [self.sps[0]]:
            self.step.genInfo("show_neighbor-%s" % sps['name'])
            show_neighbor = self.spsession[sps['name']].execute("show neighbor")
            self.step.genInfo(re.findall("169.254.", show_neighbor))
            assert_true(len(re.findall("169.254.", show_neighbor)) == 0)
            tunnel_summary =self.spsession[sps['name']].execute("show tunnel summary")
            assert_true("Down"  in tunnel_summary)
            applianceCliToShell(self.spsession[sps['name']])
            self.step.genInfo("show_ip_route-%s" % sps['name'])
            show_ip_route = self.spsession[sps['name']].execute("ip route show table 999")
            self.step.genInfo(re.findall("169.254.", show_ip_route))
            assert_true(len(re.findall("169.254.",  show_ip_route)) == 0)
            applianceShellToCli(self.spsession[sps['name']])

    def test_CFD_TE_862_tunnel_state_edgeha_interface_up_down(self):
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1="lan1", haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100,app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])
        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        time.sleep(90)
        self.check_status_of_show_neighbour_ip_route()
        self.check_status_of_show_neighbour_ip_route_ha_int_down()
        self.step.genStep("no interface lan1 shutdown")
        self.spsession[self.sps[0]['name']].execute("no interface lan1 shutdown")
        time.sleep(160)
        self.check_status_of_show_neighbour_ip_route()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteHAgroup()
            self.spsession[self.sps[0]['name']].execute("no interface lan1 shutdown")
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
