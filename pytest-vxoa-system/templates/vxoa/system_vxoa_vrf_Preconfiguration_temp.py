import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import base64
import requests


class SystemVxoaVrfPreconfigurationtemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for Preconfiguration use cases
    author: Natasha
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()

        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genInfo("Completed Initial setup")
        self.gmsrest = GmsRest()
        self.configData = None
        self.step.genStep("Fetch lan labels ")
        self.lan_labels = self.gmsrest.getLANLabels()
        self.beyond920 = compareApplianceVersion(self.spsessions[0], "9.2.0")
        self.beyond954 = compareApplianceVersion(self.spsessions[0], "9.5.4")
        self.beyond960 = compareApplianceVersion(self.spsessions[0], "9.6.0")
        self.beyond962 = compareApplianceVersion(self.spsessions[0], "9.6.2")

    def removeAppliancesFromOrch(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        if len(self.appliances) != 0:
            for appliance in self.appliances:
                if (self.drive_data["hostName"][0] in appliance['hostName']):
                        self.nepks = appliance['id']
                        deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % self.nepks)
                        time.sleep(60)
                        break

    def approveAppliance(self,appliancehostname ='autovrf3-ecva'):
        if appliancehostname == None:
            appliancehostname = self.drive_data["hostName"][0]
        discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        if discovered == []:
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        time.sleep(10)
        sp_rest = [x for x in discovered if x['applianceInfo']['reachabilityStatus'] == 1]
        time.sleep(10)
        for app in sp_rest:
            if appliancehostname in app['applianceInfo']['hostname'] :
                sp_id = app['id']
        postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % sp_id, {'id': '1.Network'})
        time.sleep(30)

    def encodeConfigdata(self,tempFile = "Test1Ymal" ):

        with open("testsuites/system/vxoa/vrf_Preconfiguration_usecases/%s" % tempFile, "r") as file:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file.read().encode()).decode()

            with open("testsuites/system/vxoa/vrf_Preconfiguration_usecases/output.yaml", 'w') as fw:
                fw.write(encoded_string)

        f = open('testsuites/system/vxoa/vrf_Preconfiguration_usecases/output.yaml','r')
        self.configData = f.read().split(',')[1]



    def verifySubnetSharing(self):
        self.step.genStep('Verify Subnet Sharing on appliances')
        rest = applianceGetByIndex(RestURL.SYSTEM,self.drive_data["hostName"][0])
        act_subnet = rest['auto_subnet']['vrf'][str(self.segId)]
        assert_true(act_subnet['add_local_lan'])
        assert_true(act_subnet['add_local_wan'])
        assert_equal(act_subnet['local_communities'] , '100:101,102:103')
        assert_equal(act_subnet['rtmap_to_subshare'] , 'default_rtmap_to_subsh')


    def validateTemplate(self,tail_url, post_data):
        cookie = createGmsRestSession()
        host = GmsTestGlobals.getGMSHost()
        url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
        data = json.dumps(post_data)
        logger.info("Post data to GMS Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
        t = cookie.split(";")
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*)', t[0])[0]
        responce = requests.post(url, data=data, headers={'X-XSRF-Token': x_xsrf_token,'Content-Type': 'application/json', 'Cookie': cookie,},
                                 verify=False)
        return responce


    def deletePassthroughTunnel(self,passthrough_tunnel="",sess=None):
        self.step.genStep('Delete Passthrough Tunnel on appliance')
        if sess == None:
            sess = self.spsessions[0]
        for pt in passthrough_tunnel:
            sess.execute('no interface tunnel %s' % pt)
        time.sleep(10)


    def GetBGP(self, appliance, vrfname='Default'):
        vrf_id = self.get_segment_id(vrfname)
        url= '/bgp/config/vrfs/{}/system'.format(vrf_id)
        d=applianceGetBySp(url,appliance)
        return d

    def DeleteBGPNeighbor(self, appliance, neighbor, vrfname='Default'):
        vrf_id = self.get_segment_id(vrfname)
        url='bgp/config/vrfs/{}/neighbor/{}'.format(vrf_id,neighbor)
        o=applianceRestDeleteBySp(url,appliance)
        self.step.genStep("{}".format(o))
        return True

    def createBIO_vrf(self, BIOdetail=None,count=1):
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bioID = []
        if BIOdetail is None:
            for i in range(1,count+1):
                overlay = "Overlay_Testol0"+"%s" % i
                BIOdetail = {'name': "Testol0"+"%s" % i,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % overlay}}

                ol_id = self.gmsrest.addOverlay(BIOdetail)
                bioID.append(ol_id)
        else:
            for overlay in BIOdetail:
                ol_id = self.gmsrest.addOverlay(overlay)
                bioID.append(ol_id)
        return bioID

    def modify_subnet_sharing(self,sp,vrf_id_list,lan_subnet_advertise,wan_subnet_advertise):
        self.step.genStep("Modify VRF Subnet Sharing")
        for vrf_id in vrf_id_list:
            post_data = {"auto_subnet":{"vrf":{str(vrf_id):{"add_local_lan":lan_subnet_advertise,
                                                            "add_local_wan":wan_subnet_advertise,
                                                            "add_local_metric":50,"add_local_asn":False,
                                                            "local_asn_filter":False,"add_local_communities":False,
                                                            "local_communities":"",
                                                            "rtmap_to_subshare":"default_rtmap_to_subsh"}}}}

            appliancePostBySp(RestURL.SYSTEM, post_data, sp)
            url = "subnets3/configured/vrfs/"+str(vrf_id)
            post_data = {"prefix": {}}
            appliancePostBySp(url,post_data,sp)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)







