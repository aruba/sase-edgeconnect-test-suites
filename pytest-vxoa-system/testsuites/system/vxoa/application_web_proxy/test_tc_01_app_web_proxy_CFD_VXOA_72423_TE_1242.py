import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_tc_01_app_web_proxy_CFD_VXOA_72423_TE_1242
]
class testTc01AppWebProxyCfdVxoa72423Te1242(SystemVxoaAppWebProxyTemp,TestCase):
    '''
        TE-1242:    Verify re-classification of External and Internal proxy flows after proxied domain application is identified from payload
        CFD JIRA:   VXOA-72423 : Failed match to application/domain/address_map (Iboss)
        author:     Pavan

        Topology:
                                                     _______________________
                                                    |    ORCHESTRATOR      |
                                                    -----------------------

               DNS/Web Server  TGA------------
                                             |
                                             ---------------------ECVA---------------ECVB -----------TGB Proxy client
                                             |
               Squid Proxy     TGA2-----------


        Testcase:    Verify re-classification of External and Internal proxy flows after proxied domain application is identified from payload

        Test steps:
            1. Configure DNS server on TGA using Bind
            2. Configure Webserver on TGA using Apache or Nginx
            3. Configure Proxy service on TGA2 using Squid
            4. In the Bind forward zone files map the lan0 connected TGA IP to ‘myserver.com’ and the lan1 connected TGA2 IP to
                ‘myproxy.com ’,  restart named services
            5. On all TGs change the /etc/resolv.conf to have only a single nameserver entry of TGA  lan0 IP
            6. In the Orchestrator define an application ‘test-app’ mapping to domain ‘myserver.com’
            7. In the Orchestrator create 2 Ovrerlays ‘Test’ and ‘Default’. Test overlay should have ACL defined to match the
                traffic for ‘test-app’
            8. Both the overlays should have breakout via Overlay as their breakout policy
            9. From TGB try and download default content from TGA via TGA2 proxy using curl command
                “ curl --proxy http://myproxy.com:3128  http://myserver.com/“
            10. On the Orchestrator flow tab check that the flow has been created and maps to Test Overlay.
                The flow should also show the First Packet Domain as ‘myproxy.com’ and
                proxied domain as ‘myserver.com’ in the AVC/DNS tab, also the Application should show as ‘test-app’ in the AVC/DNS tab.
                Under the Internet tab the flow should show as Internal.
                This would indicate re-classification of internal flows after application is identified from payload
            11. Now remove the lan0 and lan1 subnet attached to ECVA from the list of internal subnets, remove any overlapping supernet.
                Wait for the Orchestration to finish
            12. From TGB again try and download default content from TGA via TGA2 proxy using curl command
                “ curl --proxy http://myproxy.com:3128  http://myserver.com/“
            13. This time  Orchestrator flow tab should show the flow maps to Default Overlay.
                The flow should also show the First Packet Domain as ‘myproxy.com’ and proxied domain as ‘myserver.com’ in the AVC/DNS tab,
                 also the Application should show as ‘test-app’ in the AVC/DNS tab. The internet tab should show as External.
                 This would indicate re-classification of external flows does not happen after application is identified from payload

        Supported VXOA version: NA
        Feature:                DNS,APP Web Proxy
        Keyword:                DNS,APP Web Proxy
        Category/Group:         test_tc_01_app_web_proxy_CFD_VXOA_72423_TE_1242, systemtest_vxoa_app_web_proxy, application_web_proxy
    '''
    def init(self):
        self.step.genInfo("==")
        self.tga_server_files = self.drive_data['tga_server_files']
        self.tga2_proxy_files = self.drive_data['tga2_proxy_files']
        self.tgb_client_files = self.drive_data['tgb_client_files']
        self.resolv_filename = self.drive_data['resolv_filename']
        self.webserver_filenames = self.drive_data['webserver_filenames']
        self.webserver_original_files = self.drive_data['webserver_original_files']
        self.app_def = self.drive_data['app_def']
        self.dns_strings = self.drive_data['dns_strings']
        self.dns_client_strings = self.drive_data['dns_client_strings']
        self.generic_subnet = self.drive_data['generic_subnet']

        self.overlay_name_1 = "Test"
        self.overlay_name_2 = "Default"
        self.port = '3128'
        self.tgb_ip = self.tb_para['TG2_DPIP']
        self.tga_ip = self.tb_para['TG5_DPIP']
        self.tga2_ip = self.tb_para['TG1_DPIP']
        self.data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.original_subnet = copy.deepcopy(self.data)


    def test_tc_01_app_web_proxy_CFD_VXOA_72423_TE_1242(self):

        self.step.genStep("Testcase -1 | Verification of reclassification of INTERNAL proxy flows after proxied domain application is identified from payload")
        self.take_backup_of_resolv_conf()
        self.step.genStep("Copy /etc/resolv files to all to Client, Proxy and Server")
        for filename, tg in zip([self.tga_server_files[0],self.tga2_proxy_files[0],self.tgb_client_files[0]], [self.tga,self.tga2,self.tgb]):
            self.copy_files(os.path.dirname(__file__)+'/'+filename, tg['login'],tg['password'], tg['mgmt_addr'], self.resolv_filename[0])

        self.step.genStep("Take backup and Copy web DNS Server related files Server")
        for src_file, dst_file in zip(self.webserver_original_files,self.webserver_filenames):
            self.take_backup_of_webserver_files(self.tga, src_file,
                                                src_file + "_backup_TE_1242",
                                                src_file)
            self.copy_files(os.path.dirname(__file__) + '/' + dst_file, self.tga['login'],
                            self.tga['password'], self.tga['mgmt_addr'],
                            src_file)
        self.namedServiceStart()
        self.squidProxyEnable()
        self.createDeleteDomainName(self.app_def[0],self.app_def[1])
        self.configureOverlay()
        self.step.genStep("wait for 120 seconds for orchestration")
        time.sleep(120)
        self.step.genStep("orchestration completed")
        self.step.genInfo("Current internal subnet is \n \t %s"%self.data)
        
        #sample output
        # '''
        # [root@offshore9-tgb ~]#  nslookup myserver.com
        # Server:         <redacted-ip>
        # Address:        <redacted-ip>#53
        #
        # Name:   myserver.com
        # Address: <redacted-ip>
        #
        # [root@offshore9-tgb ~]#  curl --proxy http://myproxy.com:3128  http://myserver.com/
        # <html><body><h1>Hello ! From myserver.cm && It works!</h1></body></html>
        # [root@offshore9-tgb ~]#
        # '''
        self.step.genStep("Perform nslookup to server and proxy on Client")
        for domain_name in [self.dns_client_strings[0],self.dns_client_strings[1]]:
            self.step.genInfo("nslookup %s" % domain_name)
            response = self.tgb['tgsess'].execute("nslookup %s" % domain_name)
            self.step.genInfo(response)
            assert_true("Name:	"+domain_name in response)
            assert_true("Address: "+self.tga_ip or "Address: "+self.tga2_ip in response)

        self.step.genStep("Download content from Server on to the client ad verify")
        self.step.genInfo(" curl --proxy %s %s " % (self.dns_client_strings[2],self.dns_client_strings[3]))
        response = self.tgb['tgsess'].execute(" curl --proxy %s %s " % (self.dns_client_strings[2],self.dns_client_strings[3]))
        self.step.genInfo(response)
        assert_true(self.dns_client_strings[4] in response)

        time.sleep(15)

        self.step.genStep("Fetch DNS flow details")
        details_all = self.getFlowDetailRest(self.tgb_ip, self.tga_ip, self.port, self.sps[1])

        self.step.genStep("Verify DNS Flow  classification details to be internal subnet ")

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[0], details_all['AVC/DNS']['Application']['Application']))
        assert_true(self.dns_strings[0] in details_all['AVC/DNS']['Application']['Application'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[1], details_all['AVC/DNS']['Application']['Protocol']))
        assert_true(self.dns_strings[1] in details_all['AVC/DNS']['Application']['Protocol'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[2], details_all['AVC/DNS']['DNS']['First Packet Dst Domain']))
        assert_true(self.dns_strings[2] in details_all['AVC/DNS']['DNS']['First Packet Dst Domain'])

        self.step.genInfo(
            "\tExpected : %s \n\t\t\tActual : %s \n" % (self.dns_strings[3], details_all['AVC/DNS']['DNS']['Proxied Domain']))
        assert_equal(self.dns_strings[3], details_all['AVC/DNS']['DNS']['Proxied Domain'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[4], details_all['Internet']['Internet']['SDWAN Fabric']))
        assert_true(self.dns_strings[4] in details_all['Internet']['Internet']['SDWAN Fabric'])

        self.step.genInfo(
            "\tExpected : %s \n\t\t\tActual : %s \n" % (self.overlay_name_1, details_all['General']['Route']['Overlay']))
        assert_equal(self.overlay_name_1, details_all['General']['Route']['Overlay'])

        self.step.genStep("clear Flows to start next testcase")
        self.clearFlows()
        time.sleep(120)
        self.step.genStep("Flows cleared ready to start next testcase")

        self.step.genStep("Testcase -2 | Verification of reclassification of EXTERNAL proxy flows after proxied domain application is identified from payload")

        self.step.genStep("Get internal subnet  and remove known  lan0,lan1 10.x subnet to emulate  external flow")
        self.data['ipv4'].remove(self.generic_subnet[0])
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)

        self.step.genInfo("Waiting for internal subnets to get applied to appliances")
        time.sleep(120)
        self.step.genInfo("Waiting completed ,internal subnets should have been applied to appliances by now")
        new_subnet = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo("new  internal subnet is \n \t %s"%new_subnet)

        self.step.genStep("Perform nslookup to server and proxy on Client")
        for domain_name in [self.dns_client_strings[0],self.dns_client_strings[1]]:
            self.step.genInfo("nslookup %s" % domain_name)
            response = self.tgb['tgsess'].execute("nslookup %s" % domain_name)
            self.step.genInfo(response)
            assert_true("Name:	"+domain_name in response)
            assert_true("Address: "+self.tga_ip or "Address: "+self.tga2_ip in response)

        self.step.genInfo("wait for stabilzing flows")
        time.sleep(75)
        self.step.genInfo("waiting complete to avoaid timing issue")

        self.step.genStep("Download content from Server on to the client ad verify")
        self.step.genInfo(" curl --proxy %s %s " % (self.dns_client_strings[2],self.dns_client_strings[3]))
        response = self.tgb['tgsess'].execute(" curl --proxy %s %s " % (self.dns_client_strings[2],self.dns_client_strings[3]))
        self.step.genInfo(response)
        assert_true(self.dns_client_strings[4] in response)

        time.sleep(15)

        self.step.genStep("Fetch DNS flow details")
        details_all = self.getFlowDetailRest(self.tgb_ip, self.tga_ip, self.port, self.sps[1])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[0], details_all['AVC/DNS']['Application']['Application']))
        assert_true(self.dns_strings[0] in details_all['AVC/DNS']['Application']['Application'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[1], details_all['AVC/DNS']['Application']['Protocol']))
        assert_true(self.dns_strings[1] in details_all['AVC/DNS']['Application']['Protocol'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[2], details_all['AVC/DNS']['DNS']['First Packet Dst Domain']))
        assert_equal(self.dns_strings[2], details_all['AVC/DNS']['DNS']['First Packet Dst Domain'])

        self.step.genInfo(
            "\tExpected : %s \n\t\t\tActual : %s \n" % (self.dns_strings[3], details_all['AVC/DNS']['DNS']['Proxied Domain']))
        assert_equal(self.dns_strings[3], details_all['AVC/DNS']['DNS']['Proxied Domain'])

        self.step.genInfo("\tExpected : %s \n\t\t\tActual : %s \n" % (
        self.dns_strings[5], details_all['Internet']['Internet']['SDWAN Fabric']))
        assert_true(self.dns_strings[5] in details_all['Internet']['Internet']['SDWAN Fabric'])

        self.step.genInfo(
            "\tExpected : %s \n\t\t\tActual : %s \n" % (self.overlay_name_2, details_all['General']['Route']['Overlay']))
        assert_equal(self.overlay_name_2, details_all['General']['Route']['Overlay'])


    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.ENDED_FLOWS % "5m", sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details


    def configureOverlay(self):
        deleteTunnel(self.spsessions)

        self.step.genStep("Add a new overlay '%s', '%s' and apply it to appliances." % (self.overlay_name_1, self.overlay_name_2))
        data = [{'name': self.overlay_name_1,
                     'wanPorts': {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     # 'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"]},
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_"+self.overlay_name_1+"\":{\"entry\":{\"1000\":{\"application\":\""+self.app_def[1]+"\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}},
                {'name': self.overlay_name_2,
                 'wanPorts': {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                 'boostTraffic': True,
                 'overlayFallbackOption': '1',
                 # 'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"]},
                 'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                 'match': {
                     "overlayAcl": "{\"data\":{\"Overlay_" + self.overlay_name_2 + "\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}]

        for ol in data:
            self.ol_id = self.gmsrest.addOverlay(ol)
            self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
            self.step.genStep("Wait for 15 secs.")
            time.sleep(15)

    def tearDown(self):
        self.step.genStep("TE-1242 - Tear Down ")
        self.step.genInfo("===========================================================================")
        self.squidProxyEnable(start=False)
        self.take_backup_of_resolv_conf(backup=False)
        for file_name in self.webserver_original_files:
            self.take_backup_of_webserver_files(self.tga, file_name + "_backup_TE_1242",
                                                file_name, file_name,backup=False)
        self.namedServiceStart()
        self.createDeleteDomainName(self.app_def[0], self.app_def[1],delete=True)
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.original_subnet)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep("wait for 120 seconds for orchestration")
        time.sleep(120)
        self.step.genStep("orchestration completed")
