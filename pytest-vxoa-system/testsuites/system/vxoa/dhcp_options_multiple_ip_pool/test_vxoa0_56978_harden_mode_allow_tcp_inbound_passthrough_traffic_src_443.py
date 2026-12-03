import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common import utils
from api.common.temp_dependency import *
import appliancehelper
import UpgradeAppliance
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.globals import GmsTestGlobals
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_vxoa_56978_harden_mode_allow_tcp_inbound_passthrough_traffic_src_443
]
class Test_vxoa_56978_harden_mode_allow_tcp_inbound_passthrough_traffic_src_443(SystemVxoaDhcpServerISC4NewTemp,
                                                                                TestCase):
    """
    VXOA-61449: CFD Harden mode allow all TCP inbound passthough traffic from source port 443
    author: <redacted>
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.orig_deploymentjson = None
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1_wanem2ip1 = self.tb_para['SP3_APPIP']
        self.acl_name = "test_tcp_443"
        self.gmsrest = GmsRest()
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")
        self.beyond9040 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0391')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0390')))
        self.gms_beyond_9040 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.0.4')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.overlay_name = "tcp_443"


    def test_vxoa_56978_harden_mode_allow_tcp_inbound_passthrough_traffic_src_443(self):
        self.init()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.configOverlay()
        json_data['modeIfs'].pop(1)
        for i in range(len(self.wan_labels)):
            if json_data['modeIfs'][i]["ifName"] == "wan1":
                json_data['modeIfs'][i]["ifName"] = "wan1"
                json_data['modeIfs'][i]['applianceIPs'][0]['harden'] = 1
            break
        #appliancePostBySp(RestURL.FLOW_RESET,self.sps[0])
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.tgs[2]['tgsess'].execute(('hping3 -S %s -p 45123 -s 443 -c 1 -a ' + lab_credentials.get('ip_0385'))%self.sp1_wanem2ip1)
        ret_val = applianceGetBySp(RestURL.FLOWS_ACTIVE_LAST5M, self.sps[0])['flows']
        flows = [x for x in ret_val if str(x[26]) == "tcp" and x[10] == 443]
        for flow in flows:
            if self.sp1_wanem2ip1 in str(flow[16]):
                if "Passthrough" in flow[27]:
                    logging.error('TCP Traffic is allowed in harden mode on port 443')
                elif "Policy drop" in flow[27]:
                    self.step.genInfo("Traffic is dropped in FW harden mode")
        self.teardown()



    def teardown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)


    def configOverlay(self, data=""):
        #Add acl
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.delTunnelGroup()
        self.cancelBuildtunnel()
        if (data == ""):
            data = {"name": self.overlay_name,
                    "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_tcp_443\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                    },
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": 1,
                    "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]])], #,str(self.wan_labels[self.drive_data['wan_labels'][1]])
                                "backup": [str(self.wan_labels[self.drive_data['wan_labels'][1]])],
                                #"multiCrossConnect": self.multiCrossConnect
                                },
                    "internetPolicy": {}
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        #self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo("THE LIST OF APPLIANCES: ")
        #self.step.genInfo(json.dumps(appliances, indent=4))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['OFFSHORE9-ECVA', 'OFFSHORE9-ECVB']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay.") #underlay only MPLS*2
        tunnel_spsession = [self.spsessions[0],self.spsessions[1]]
        for spsession in tunnel_spsession:
            self.verifyTunnelsUpCount(spsession, max_tun=2)

    def delTunnelGroup(self):
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo(
                'Tunnel group not supported in the current appliance/GMS version hence skipping this step')
        else:
            tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
            for intf in tunnelGroup:
                groupsId = intf['id']
                # self.step.genInfo("groupsId:%s" % groupsId)
                deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)

    def cancelBuildtunnel(self,tunnelGroMan="false"):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn off tunnel groups manager
        :return:
        """
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo('Tunnel group not supported in the current appliance/GMS version hence skipping this step')
        else:
            data = {
                "enable": tunnelGroMan
            }
            res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)
            #self.step.genInfo(res)


    def verifyTunnelsUpCount(self, spsession, max_tun, loops=15, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." %spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)