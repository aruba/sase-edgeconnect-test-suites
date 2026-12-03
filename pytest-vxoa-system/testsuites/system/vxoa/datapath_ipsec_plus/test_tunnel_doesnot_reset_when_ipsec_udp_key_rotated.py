import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import datetime
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_tunnel_doesnot_reset_when_ipsec_udp_key_rotated
]
class TestTunnelDoesnotResetWhenIpsecUdpKeyRotated(TestCase):
    """
    VXOA-49952:Tunnel doesn't reset when  IPSec UDP Key is rotated
    author: Roxanne

    1. Set up IPSec-UDP  tunnels
    2. Set UDP IPSec Key Rotation: Every 1 hours(s)
    3. Wait for 1 hour
    4. Check Audit logs for checking key rotation
    5. Check Tunnel status to make sure that Tunnel is UP for more than one hours

    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tgs_info = createSpecificTgInfos(['tga1', 'tgb1'], params_match_rule='full')
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.mode = "ipsec_udp"
        self.orig_version_gms = GmsTestGlobals.getGMSVersion()

    def test_tunnel_doesnot_reset_when_ipsec_udp_key_rotated(self):
        self.__createIPSecUDPTunnels()
        self.__configIPSecUDPKeyRotation()
        self.__verifyTunnelUpdateTime()
        # 47s
        self.start_time = int(round(time.time() * 1000))
        self.step.genStep("wait for 1 hour")
        time.sleep(3600)
        time.sleep(5)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        assert_true(self.__checkAuditLog())
        uptime = self.__verifyTunnelUpdateTime()
        # 1h 0m 52s
        assert_true("1h" in uptime, "Tunnel uptime not greater than 1h, meaning tunnel may have gone down during UDP key rotation")

    def __createIPSecUDPTunnels(self):
        self.startOverlayManager()
        self.configLabelsOnSP()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': []})

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.mode)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = self.mode
        manager_data['settings']['2']['mode'] = self.mode
        manager_data['settings']['3']['mode'] = self.mode
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def applyOverlay(self, bonding_policy, wan_ports={'primary':['1'], 'backup': []}):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep('Configure IPSec UDP Tunnel between SP1 and SP2')
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        ol = {'name': "ipsec_udp_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {"overlayAcl":"{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
              'internetPolicy': {}}
        ol_id = self.gmsrest.addOverlay(ol)
        self.gmsrest.addApplyOverlays(overlayid=ol_id)

        time.sleep(90)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=60, interval=15)

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            #rtr3-wan0
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            sess.execute("system router %s ip %s label 1" % (route_name_wan[0], wan_ips[0]))

    def __verifyTunnelUpdateTime(self):
        self.step.genStep('Verify tunnel uptime')
        response = getTunnelInfo(self.spsessions[0])
        updatetime = response['Uptime']
        self.step.genInfo("Uptime: %s" % updatetime)
        return updatetime

    def __configIPSecUDPKeyRotation(self):
        self.step.genStep("Configure IPSec UDP Key Rotation: Every 1 hours(s)")
        #localtime = datetime.datetime.now().strftime('%s')
        localtime = int(round(time.time()))
        #1564543200
        self.step.genInfo(localtime)
        #data = {"schedule": {"recurrence": {"hourly": 1},
        #                     "effectiveTime": localtime},
        #        "jobCategory": 7, "config": {},
        #        "targetAppliance": {"nePks": [], "groupPks": ["0.Network"]}}

        data = {
                "maxActivationWaitTime": 0.5,
                "persistSeed": True,
                "scheduleConfig": {
                    "enabled": True,
                    "schedule": {
                         "recurrence": {
                            "hourly": 1
                         },
                         "effectiveTime": localtime
                    }
                },
                "seedLifeTimeDuration": 0
        }
        #postGmsRestSession(GmsRestURL.GMS_JOB, data)
        postGmsRestSession(GmsRestURL.IKELESSCONFIG, data)

    def __checkAuditLog(self):
        # gms old rest api: https://<redacted-ip>/gms/rest/action?limit=100&logLevel=1&username=&appliance=&_=1568967151852
        # gms new changes: GMS-15489 Improve Actionlog Tab
        # 1. Audit Logs tab restricts queries to past 24 hours if no start/end time are given
        # 2. /action REST API requires start and end time and limits sub-queries by timerange
        # gms new rest api: https://<redacted-ip>/gms/rest/action?limit=100&logLevel=1&username=&appliance=&startTime=1568881440000&endTime=1568967840000&_=1568967445294

        localtime = int(round(time.time() * 1000))
        if not compareVersion(self.orig_version_gms, "8.5"):
            auditlog = getGmsRestSession(GmsRestURL.ACTION_LIMITED % localtime)
        else:
            self.end_time = int(round(time.time() * 1000))
            auditlog = getGmsRestSession(GmsRestURL.ACTION_LIMITED_NEW % (self.start_time, self.end_time, self.end_time))

        self.step.genInfo(auditlog)
        """
        1: {id: 2598, user: "OverlayManager", ipAddress: null, nepk: "0.NE", name: "Activate IPSec UDP key",…}
        completionStatus: true
        description: "Activate IPSec UDP key"
        endTime: 1564470078071
        guid: null
        hostName: "SYSTEST6-VXA"
        id: 2598
        intLogLevel: 1
        intTaskStatus: 2
        ipAddress: null
        logLevel: "INFO"
        name: "Activate IPSec UDP key"
        nepk: "0.NE"
        percentComplete: 100
        queuedTime: 1564470077782
        result: "IPSec UDP key successfully activated"
        startTime: 1564470077798
        taskStatus: "COMPLETED"
        user: "OverlayManager"
        userActionId: ""
        """
        for line in auditlog:
            if "Change IPsec UDP key" in line['description']:
                self.step.genInfo(" 'Change IPSec UDP key' in audit log")
                return True

        self.step.genInfo(" 'Change IPSec UDP key' not in audit log")
        return False

    def tearDown(self):
        try:
            self.step.genStep("Reset tunnels.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

