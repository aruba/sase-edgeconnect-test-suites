import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsdatabase import setGeoLocation
from api.common.cli_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_vxoa_56117_repro
]
class TestVxoa52782Repro(SystemVxoaTemp, TestCase):
    """
    VXOA-56662:Test case to reproduce the issue VXOA_56117
    author: subhasish
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.drive_data_VXOA_56117 = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.HA_appliances = self.drive_data_VXOA_56117['HA_appliances']
        self.flow_ips = self.drive_data_VXOA_56117['flow_ips']
        self.traffic_endpoints = self.drive_data_VXOA_56117['traffic_endpoints']

    def test_VXOA_56117_repro(self):
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1="lan1", haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100,app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])
        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        tunnel_detail = self.spsession[self.sps[0]['name']].execute("show tunnel Passthrough_MPLS1_ForHA")
        lines = tunnel_detail.splitlines()
        for line in lines:
            if "Tunnel ID:" in line:
                line= line.strip()
                tunid = line.split(':')[1].split(" ")[-1]
                break
        #tunbug_res = self.spsession[self.sps[0]['name']].execute("tunbug ni")
        tunbug_res = self.spsession[self.sps[0]['name']].execute("tunbug nl3")
        tunbug_lines = tunbug_res.splitlines()
        for i in range(len(tunbug_lines)):
            #if "name:wan0" in tunbug_lines[i]:
            if "name:wan0" in tunbug_lines[i] or 'wan0:' in tunbug_lines[i]:
                self.step.genInfo("tunbug result line is %s" % tunbug_lines[i])
                index = 2
                #if '|' not in tunbug_lines[i + index]:
                #    index = 3
                ## actual_id = tunbug_lines[i+2].split("|")[1]
                while('|' not in tunbug_lines[i + index]):
                    index += 1
                actual_id = tunbug_lines[i + index].split("|")[1]
                break
        assert tunid != actual_id, "wan0 passthrough id in tunbug and passthrough HA tunnel id matched. bug reproduced"
        self.add_route_map_cli(sp=self.sps[0], mapname="map1", priority=10, match="any", tunnel="Passthrough_MPLS1_wan0", down_action="pass-through")
        self.sendallTraffic(src=self.traffic_endpoints[0], dst=self.traffic_endpoints[1], ping=True)
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], sp=self.sps[0], port='0', section='General', sub_section='Route', flow_field='Tx Action', value='Passthrough_MPLS1_wan0')

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortTraffic()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.delete_route_map_cli(sp=self.sps[0], mapname="map1", priority=10)
            self.deleteHAgroup()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
