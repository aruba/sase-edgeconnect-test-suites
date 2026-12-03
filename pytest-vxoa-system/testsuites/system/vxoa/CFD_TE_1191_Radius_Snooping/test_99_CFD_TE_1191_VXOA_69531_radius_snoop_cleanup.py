import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

pytestmark = [
    pytest.mark.test_CFD_TE_1191_VXOA_69531_radius_snooping,
    pytest.mark.test_99_CFD_TE_1191_VXOA_69531_radius_snoop_cleanup
]
class test99CFDTE1191VXOA69531RadiusSnoopCleanUp(systemVxoaRadiusSnoopingCFDTemp,unittest.TestCase):
    '''
        TE-1191:    Tunneld hangs and crashes while snooping RADIUS packets with improper attribute length values
                VXOA-69531 Appliance rebooted due to process tunneld in non-responsive <redacted-ip>_94654
                Setup file for testcases automation scripts.
        author:     pavan
        Topology:
                    TGA[client] ------------------------ ECVA------------wanem-------------ECVB------------------------TGB[Server]
                    Run Radius                                                                                          Run radius
                    client utility                                                                                     sever utility
                    eth1 IP:<redacted-ip>             Lan0 IP:<redacted-ip>                 Lan0 IP:<redacted-ip>         eth1 IP:<redacted-ip>

        Test steps:
                    1.The above topology will be used
                    2.Restore the custom configured Routes on TG
                    3.Restore Deployment page to original state in accordance with init script Ips
                    4.Remove any applied BIO
                    5.Delete BIO

        Supported VXOA version: 9.2.0+
        Feature:                Radius Snooping
        Keyword:                Radius Snooping
        Category/Group:         test_CFD_TE_1191_VXOA_69531_radius_snooping
        '''
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step.genInfo("Hi inside testcase")
        self.filenames = self.drive_data['files']
        self.destination_path = self.drive_data['dest_path']
        self.tgs_instrumented_ip = self.drive_data['tgs_instrumented_ip']
        self.tgs_nw_ip = self.drive_data['tgs_nw_ip']
        self.appliances_instrumented_ip = self.drive_data['appliances_instrumented_ip']
        self.log_patterns = self.drive_data['log_patterns']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(self.drive_data['tgs_name'], 'full')
        self.gmsrest = GmsRest()

        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']

        # Overlay
        self.ol = self.drive_data['overlay_name'][0]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False

        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.acl_name = self.drive_data['acl_name'][0]
        self.acl_config = [self.drive_data['acl_config']]


    def test_99_CFD_TE_1191_VXOA_69531_radius_snoop_cleanup(self):
        try:
            self.step.genStep("Restore TG routes and Ip addresess")
            self.restore_tgs(self.tgs[0])
            self.restore_tgs(self.tgs[1])
            self.step.genStep("Restore deployment page")
            self.update_lan0_ip(self.sps[0], self.tb_params['SP1_APPIP'])
            self.update_lan0_ip(self.sps[1], self.tb_params['SP2_APPIP'])
            self.step.genStep("Delete BIO")
            self.removeBIO()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
