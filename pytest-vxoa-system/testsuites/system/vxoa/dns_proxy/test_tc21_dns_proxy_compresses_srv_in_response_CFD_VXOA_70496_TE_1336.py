import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.tShark import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc21_dns_proxy_compresses_srv_in_response_CFD_VXOA_70496_TE_1336
]
class testtc21dnsproxycompressessrvinresponseCFDVXOA70496TE1336(SystemVxoaDNSProxyTemp, TestCase):
    '''
        TE-1336:    DNS Proxy compresses SRV records in the response packet
        CFD JIRA:   VXOA-70496
        author:     jkumar

        Topology for Repro :-

            (BIND DNS SERVER) TGA2---| ECV-A| ------------------|ECV-D|( (DNS Proxy)----TGD(DNS CLIENT)

        Testcase:    DPI status match of malformed DNS queries

        Test steps:
            1.Configure a loopback interface with any /32 IP on DUT and use the loopback to enable DNS Proxy.
            2.The loopback needs to be advertised as an internal route via subnet sharing to peer ECV-A.
            3.Use IP of TGA2 interface connected to ECV-A as Server address for .com domains in
                Proxy and <redacted-ip> as alternate server address
            4.Turn on packet capture for port 53 at both TGA2 and TGD interfaces connected to the appliances
                e.g “ tcpdump -i eth1 port 53 -w snoop_tga2.pcap“
            5.Send a DNS query for SRV record  using nslookup and check the response as given below from TGD

                ## Query
                 nslookup -type=srv _sips._tcp.sy03.hosted-au.bcld.webex.com <redacted-ip>
                    Server:         <redacted-ip>
                    Address:        <redacted-ip>#53

                    Non-authoritative answer:
                    _sips._tcp.sy03.hosted-au.bcld.webex.com        service = 5 50 8934 hosted41ab-au.bcld.webex.com.

                    Authoritative answers can be found from:
                    com     nameserver = skumar-tga2.example.com.
                    hosted41ab-au.bcld.webex.com    internet address = <redacted-ip>
                    skumar-tga2.example.com internet address = <redacted-ip>


        Supported VXOA version: <redacted-ip>+
        Feature:                DNS Proxy
        Keyword:                 DNS Proxy
        Category/Group:         systemtest_vxoa_dns_proxy
    '''

    def init(self):
        self.port = '53'
        self.tgs_name = self.drive_data['tgs']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.tgc_filename = self.drive_data['tgc_filename']
        self.resolv_filename = self.drive_data['resolv_filename']
        self.domain_names = self.drive_data['domain_names']
        self.loopbacks=self.drive_data['loopbacks']
        self.overlay_name_1 = "Test"
        self.overlay_name_2 = "Default"
        self.tgc_ip = self.tb_params['TG2_DPIP']
        self.dns_server_ip = self.tb_params['autofeat1-tga-eth1']
        self.tgc_eth1 = self.tb_params['TG4_DPIP']
        self.success_msgs = ['True','False']
        self.catchall = self.drive_data['overlays'][0]
        self.apply_overlays = {self.catchall: None}
        self.dnsserversA_domain="*.com"
        self.filter_ip=self.drive_data['filter_ip']


    def test_tc21_dns_proxy_compresses_srv_in_response_CFD_VXOA_70496_TE_1336(self):
        self.step.genStep("TE-1336:   DNS Proxy compresses SRV records in the response packet")
        self.tgc = self.tgs[0]
        self.tga = self.tgs[1]
        self.tsharkobj = tshark(self.tgc['tgsess'])
        self.tsharkobj1 = tshark(self.tga['tgsess'])
        self.configureInternalSubnet()
        self.applyOverlays()
        self.systemVxoaDnsProxy(enablednsproxy=True, dns_ip=self.dns_server_ip, domain="*.com", addloopback=True,
                                resolution_expected=False)
        self.disable_dns_name_compression()
        self.sendDNSQueryAndVerifyResponseLength()

    def tearDown(self):
        self.step.genStep("TE-1336 - Tear Down ")
        self.step.genInfo("===========================================================================")
        try:
            self.spsession[self.sp['name']].execute('dns-proxy name-compression disable')
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, self.subnet_data)
            self.disablednsproxy(sps=[self.sp])


    def disable_dns_name_compression(self):
        self.step.genStep("Disable DNS Name Compression")
        self.spsession[self.sp['name']].execute('dns-proxy name-compression disable')

    def configureInternalSubnet(self):
        self.step.genStep("Configure internal subnets")
        get_subnet = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS)
        self.subnet_data = get_subnet
        get_subnet["subnets"].append( self.loopbacks[1])
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, get_subnet)
        self.step.genInfo(res)

    def sendDNSQueryAndVerifyResponseLength(self):

        portFilter='"dst net %s and (udp port 53)"' %  self.filter_ip[0]
        self.tsharkobj.startTsharkWithProtoFilter('eth1', portFilter)
        portFilter1 = '"src net %s and (udp port 53)"' %  self.filter_ip[1]
        self.tsharkobj1.startTsharkWithProtoFilter('eth1', portFilter1)

        res = self.tgc['tgsess'].execute("nslookup -type=srv _sips._tcp.sy03.hosted-au.bcld.webex.com %s" % self.dns_server_ip)
        self.step.genInfo(res)

        time.sleep(60)
        self.step.genStep("Stop packet capture on collector[TGc]")
        self.tsharkobj.abortTshark()

        self.step.genInfo("Convert pcap file to json")
        jsonfile = self.tsharkobj.convertToJson()
        self.step.genInfo("json file for analysis")
        self.scpfile_from_tg(jsonfile, jsonfile,tgs=self.tgc)
        with open(jsonfile, 'r') as file:
            jsonfile_dst = json.load(file)
        value_response_dst = jsonfile_dst[0]['_source']['layers']['dns']['Answers'][
            '_sips._tcp.sy03.hosted-au.bcld.webex.com: type SRV, class IN, priority 5, weight 50, port 8934, target hosted41ab-au.bcld.webex.com'][
            'dns.resp.len']

        self.step.genInfo(jsonfile_dst)

        time.sleep(60)
        self.step.genStep("Stop packet capture on collector[TGa]")
        self.tsharkobj1.abortTshark()

        self.step.genInfo("Convert pcap file to json")
        dns_server_jsonfile = self.tsharkobj1.convertToJson()
        self.step.genInfo("json file for analysis")
        self.scpfile_from_tg(dns_server_jsonfile, dns_server_jsonfile,tgs=self.tga)
        with open(dns_server_jsonfile, 'r') as file:
            jsonfile_src = json.load(file)
        # jsonfile_dst = json.load(jsonfile)
        self.step.genInfo(jsonfile_src)
        value_response_src=jsonfile_dst[0]['_source']['layers']['dns']['Answers']['_sips._tcp.sy03.hosted-au.bcld.webex.com: type SRV, class IN, priority 5, weight 50, port 8934, target hosted41ab-au.bcld.webex.com']['dns.resp.len']
        assert_true(int(value_response_src) == int(value_response_dst), "Response length is same on both DNS server Answer and DNS client Answer")




    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        overlays = self.gms_rest.getOverlays()
        for ol, nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gms_rest.addApplyOverlays(nepk=nepk, overlayid=id)

    def scpfile_from_tg(self,filename , path,tgs=None):
        command = "scp -r "  + tgs['login'] + "@" + tgs['mgmt_addr'] + ":" + path + " " + filename
        child = pexpect.spawn(command,timeout=180)
        time.sleep(5)
        self.step.genInfo('cmd %s' %(command))
        time.sleep(5)
        i = child.expect(['assword', r"yes/no"], timeout=None)
        if i == 0:
            child.sendline(tgs['password'])
        elif i == 1:
            child.sendline("yes")
            child.expect("assword:", timeout=60)
            child.sendline(tgs['password'])
        data = child.read()
        child.close()



