import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

pytestmark = [
    pytest.mark.test_CFD_TE_1191_VXOA_69531_radius_snooping,
    pytest.mark.test_00_CFD_TE_1191_VXOA_69531_radius_snoop_setup
]
class test00CFDTE1191VXOA69531RadiusSnoopSetup(systemVxoaRadiusSnoopingCFDTemp, unittest.TestCase):
    """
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
                1. The above topology will be used
                2. The custom client scripts will be used on TG-A to emulate Radius client
                3. The custom server script  will be used on TG-B to emulate Radius server
                4. The IP addressing indicated on the lan side of DUTs and TGs has to be used exactly as  shown in the image,
                   this is because the custom script uses the same .
                5. There are 3 client side utilities (compiled c scripts) which are for generating pkts with malformed attribute,
                   attribute length =0, and incorrect attribute length respectively.
                   There is another client side utility for valid pkts which will be used for verification.
                   These need to be used on TG-A
                6. There is a Server side utility that will emulate the Radius CPPM server when launched
                7. Custom Template file needs to copied to appliance (DUT) for radius snooping to happen

    Supported VXOA version: 9.2.0+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         test_CFD_TE_1191_VXOA_69531_radius_snooping
    """

    def init(self):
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


    def test_00_CFD_TE_1191_VXOA_69531_radius_snoop_setup(self):

        self.step.genStep("copy c compiled radius client files to client - %s" %self.tgs[0]['name'])
        self.copy_files(os.path.dirname(__file__)+'/'+self.filenames[1], self.tgs[0]['login'], self.tgs[0]['password'], self.tgs[0]['mgmt_addr'], self.destination_path[0])
        self.copy_files(os.path.dirname(__file__)+'/'+self.filenames[2], self.tgs[0]['login'], self.tgs[0]['password'], self.tgs[0]['mgmt_addr'], self.destination_path[0])
        self.copy_files(os.path.dirname(__file__)+'/'+self.filenames[3], self.tgs[0]['login'], self.tgs[0]['password'], self.tgs[0]['mgmt_addr'], self.destination_path[0])

        self.step.genStep("copy c compiled radius server files to server - %s" %self.tgs[1]['name'])
        self.copy_files(os.path.dirname(__file__)+'/'+self.filenames[0], self.tgs[1]['login'], self.tgs[1]['password'], self.tgs[1]['mgmt_addr'], self.destination_path[0])

        self.step.genInfo("take template file backup before copying")
        self.take_user_profile_template_file_bkp(self.spsessions[0])

        self.step.genStep("copy radius snoop template  file to DUT - %s" %self.spsessions[0].session['name'])
        self.copy_files(os.path.dirname(__file__)+'/'+self.filenames[4], self.spsessions[0].session['login'], self.spsessions[0].session['password'], self.spsessions[0].session['mgmt_addr'], self.destination_path[1])

        self.step.genStep("Enable radius snooping on gms")
        self.enableSubnetSharingAndAddLocal()

        self.step.genStep("reboot after cpying files")
        self.rebootAppliance(self.spsessions[0])

        self.step.genStep("restore sp session handle after reboot")
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Enable radius snooping on appliance vxa & vxb")
        self.enableRadiusSnooping0nAppliance(self.spsessions[0])

        self.step.genStep("Configure custom IP on eth1 of TGs ")
        self.config_instrumented_ip_on_tgs(self.tgs[0], self.tgs_instrumented_ip[0])
        self.config_instrumented_ip_on_tgs(self.tgs[1], self.tgs_instrumented_ip[1])

        self.step.genStep("Configure ip route for  eth1 ip of TGs ")
        self.config_route_to_instrumented_ip_on_tgs(self.tgs[0], self.tgs_nw_ip[1], self.appliances_instrumented_ip[0])
        self.config_route_to_instrumented_ip_on_tgs(self.tgs[1], self.tgs_nw_ip[0], self.appliances_instrumented_ip[1])

        self.step.genStep("Update Lan0 IPs to custom IPs on appliances to match instrumented IPs on TGs")
        self.update_lan0_ip(self.sps[0], self.appliances_instrumented_ip[0])
        self.update_lan0_ip(self.sps[1], self.appliances_instrumented_ip[1])

        self.step.genInfo(" Creating Overlay ")
        self.createBIO()

        self.step.genInfo(" Apply Overlay ")
        self.applyBIO()
        time.sleep(120)

    def tearDown(self):
        try:
            self.step.genInfo("I do nothing in teardown please run cleanup suite to clean the mess")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
