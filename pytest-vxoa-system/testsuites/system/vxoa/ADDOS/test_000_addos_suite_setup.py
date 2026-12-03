import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_000_addos_suite_setup
]
class Test000AddosSuiteSetup(SystemVxoaAddos, TestCase):
    """
     VXOA-73778 setup test case for addos feature test cases.
    author: gboga
    Test steps:
            1. Create Red, Blue segments
            2. Create Red, Blue zones
            3. Enable subnet sharing for all the vrfs
            4. update deployment page with proper labels (MPLS1, INET1)
            5. create bio and apply it
            6. Enable baseline learning feature.
            7. Configure Baseline settings parameters
            8. update the /etc/cron.d/addos_cron file to run addos_algorithm.py file to every 2 minutes
            9. Enable advance stats collection
            10. Disable legacy stats collection
    Feature Name: Adaptive DDOS (ADDOS)
    Support From: 9.5.0+
    """
    def init(self):

        self.all_segments = self.drive_data['all_segments']
        self.vrfs_sp1 = [self.all_segments[0], self.all_segments[1], self.all_segments[2]]
        self.vrfs_sp2 = [self.all_segments[0], self.all_segments[1], self.all_segments[2]]
        self.zones = self.drive_data["all_zones"]
        self.app_a_interfaces = self.drive_data["app_a_lan_intrfcs"]
        self.app_b_interfaces = self.drive_data["app_b_lan_intrfcs"]
        self.app_a_wan_labels = self.drive_data['all_wan_labels']
        self.app_b_wan_labels = self.drive_data['all_wan_labels']
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.ecva_vrfs = self.drive_data['ecva_vrfs']
        self.ecvb_vrfs = self.drive_data['ecvb_vrfs']
        self.BIO = self.drive_data["BIO"][0]
        self.ecva_lan_ips = [self.tb_params[x] for x in self.drive_data['ecva_lan_intf_perfv']]
        self.ecva_wan_ips = [self.tb_params[x] for x in self.drive_data['ecva_wan_intf_perfv']]
        self.ecvb_lan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_lan_intf_perfv']]
        self.ecvb_wan_ips = [self.tb_params[x] for x in self.drive_data['ecvb_wan_intf_perfv']]
        self.ecva_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_lan_ips]
        self.ecva_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecva_wan_ips]
        self.ecvb_lan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_lan_ips]
        self.ecvb_wan_nw_ids = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.ecvb_wan_ips]
        self.default_segment_id = self.get_segment_id(self.default_segment)
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.blue_segment_id = self.get_segment_id(self.blue_segment)
        self.zones_add = self.drive_data["zones"][1:]
        self.zones_all = self.zones[:2] + self.drive_data["zones"]

    def test_000_addos_suite_setup(self):

        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")
        self.init()

        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                               "2": {"name": "INET1", "active": True, "topology": 0},
                               "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0},
                               "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                               "5": {"name": "Data", "active": True, "topology": 0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        self.step.genInfo("add zones: %s" % self.zones_add)
        self.create_zones(self.zones_add)
        self.step.genStep("Enable subnet sharing on all the appliances for all the segments")
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs, zones=self.zones_all)
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels, vrfs=self.ecvb_vrfs, zones=self.zones_all)
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0], self.sps[1]])

        self.step.genStep("Enable Baseline Learning on appliance A")
        status = self.enable_baseline_learning([self.allspsessions[0]])
        assert_true(status)
        self.step.genStep("Configure Base line settings")
        training_period = 3
        stat_interval = 1
        baseline_cycle_interval = 1
        addos_peak_file_interval = 1
        self.config_baseline_settings([self.allspsessions[0]], training_period, stat_interval, baseline_cycle_interval, addos_peak_file_interval)
        self.step.genStep("Update /etc/cron.d/addos_cron file to run addos_algorithm.py for every minute on appliance A")
        applianceCliToShell(self.allspsessions[0])
        # self.allspsessions[0].execute("sed -i 's/50 \* \* \* \*/\* \* \* \* \*/g' /etc/cron.d/addos_cron")
        self.allspsessions[0].execute("sed -i 's/[0-9]\+ \* \* \* \*/\* \* \* \* \*/g' /etc/cron.d/addos_cron")
        res = self.allspsessions[0].execute("cat /etc/cron.d/addos_cron")
        assert_true("* * * * *" in res)
        applianceShellToCli(self.allspsessions[0])
        sc_status = self.getStatsCollectionStatus()
        assert_true(sc_status)
        assert_true(sc_status['scToApplianceCount']["1"] == 2 and sc_status['reachability']["1"] == True)
        # isEnabled = self.getStatsCollectionMigrationStatus()
        # if isEnabled['advanceStatsCollectionEnabled'] == False:
        #     # if it already enabled, it's returning 500 error, with message "New stats collection is already enabled."
        #     # 500 error code is handled by urllib library code so basically it's call failure. that a reason we are calling if it's only false.
        #     out = self.enableAdvanceStatsCollection()
        #     assert_true(out['advanceStatsCollectionEnabled'])
        #     self.step.genInfo(out)
        # else:
        #     assert_true(isEnabled['advanceStatsCollectionEnabled'])
        #
        # isEnabled = self.getStatsCollectionMigrationStatus()
        # if isEnabled['legacyStatsCollectionDisabled'] == False:
        #     out = self.disableLegacyStatsCollection()
        #     assert_true(out['legacyStatsCollectionDisabled'])
        #     self.step.genInfo(out)
        # else:
        #     assert_true(isEnabled['legacyStatsCollectionDisabled'])

        self.step.genStep("Enable Advanced Security license on the appliances to get the stats files under /var/opt/tms/stats2/flows/addos path")
        for spsession in self.allspsessions:
            spsession.execute('system eclicense feature adv_sec_standard display-name "EC-AS"')
            spsession.execute('system eclicense feature adv_sec_standard req-value 1')

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



