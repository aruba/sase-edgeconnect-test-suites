'''
Created on 05/2/2014

@author: bdong
'''
import lab_credentials
from tghelper import createTgSessions
from api.common.utils import doScp
from loadcsvfile import ReadCSVConfigFile
import unittest_globals
import logging
import time, random
import string

def createAllTgInfos(user=None, password=None, ssh_private_key=None):
    """
    Get all tgs infos and create the ssh sessions to tgs.
    Return: return a list with tgs datapath informations:
           [{'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'pyunit-tga', 'datapath_if': 'eth1', 'datapath_ip': '<redacted-ip>', 'role': 'tgcli', 'tgsess': <session.Traffic_Generator object at 0x7f4e19ee64d0>, 'app_ip': '<redacted-ip>', 'login': 'root', 'password': '<redacted>', 'id': 601L},
            {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'pyunit-tgb', 'datapath_if': 'eth1', 'datapath_ip': '<redacted-ip>', 'role': 'tgcli', 'tgsess': <session.Traffic_Generator object at 0x25a61d0>, 'app_ip': '<redacted-ip>', 'login': 'root', 'password': '<redacted>', 'id': 605L}]
    """
    testbed = unittest_globals.UnitTestGlobals.getTestbed()
    tgs = testbed.TGs()
    tgsess = createTgSessions(user=user, password=password, ssh_private_key=ssh_private_key)
    for tg_num, tg in enumerate(tgs):
        tg['tgsess'] = tgsess[tg_num]
    tgs.sort(key=lambda x: x.get('name')[-1])
    for tg_num, tg in enumerate(tgs):
        dp_ip = "TG%s_DPIP" % (tg_num + 1)
        dp_if = "TG%s_DP_IF" % (tg_num + 1)
        ap_ip = "SP%s_APPIP" % (tg_num + 1)
        tg['datapath_ip'] = testbed.testbed['parameters'][dp_ip]
        tg['datapath_if'] = testbed.testbed['parameters'][dp_if]
        tg['app_ip'] = testbed.testbed['parameters'][ap_ip].strip()
    if int(ReadCSVConfigFile("config.csv")["Selenium_appliance"]):
        tgs.reverse()
    return tgs

def createSpecificTgInfos(tgs_name = [], params_match_rule='common', user=None, password=None, ssh_private_key=None):
    """
    Get specific tgs infos and create the ssh sessions to tgs.
    Params:
        tgs_name: [sk-tga1, sk-tga2, sk-tgb1, sk-tgc2, ...] tgs names list.
        params_match_rule:
            common: general/common match, the old way to get tg info from Parameters like: TG1_DPIP, SP1_APPIP
            full: full match, the new way to get tg info from Parameters like: tga1-eth1
    Return:
        return a list with tgs datapath informations, same format as output of createAllTgInfos()
        NOTE: To externally configure app_ip depend on what appliance you want to use, e.g.
            sk-vxa1(wan0) <- VR1(G2) <- sk-tga1(eth1) -> VR1(G4) -> sk-vxa2(wan0)
            app_ip: <redacted-ip>                                     app_ip: <redacted-ip>
    Example:
        # TGs
        self.tgs_name = ['tga', 'tgc', 'tgf']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        # TGs
        self.tgs_name = ['DC-TG1', 'DC-TG2', 'DC-TG3']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        # TGs
        self.tgs_name = ['sk-tga1', 'sk-tgb3', 'sk-tgc2', 'sk-tgd1']
        self.tgs = createSpecificTgInfos(self.tgs_name, params_match_rule='full')
    """
    if len(tgs_name) == 0:
        tgs = createAllTgInfos(user=user, password=password, ssh_private_key=ssh_private_key)
    else:
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        tgs = testbed.TGs()
        logging.info('Get specific tgs: %s' % tgs_name)
        tgs_tmp = []
        for name in tgs_name:
            for tg in tgs:
                if tg['name'].endswith(name):
                    tgs_tmp.append(tg)
                    break
        tgs = tgs_tmp
        # for tg in tgs:
        #     logging.info("%s: %s" % (tg['name'], tg))
        # logging.info(tgs_name)
        tgsess = createTgSessions(tgs_name, user=user, password=password, ssh_private_key=ssh_private_key)
        #logging.info("tgsess: %s" % tgsess)
        for tg_num, tg in enumerate(tgs):
            tg['tgsess'] = tgsess[tg_num]
            if params_match_rule == 'common':
                tg_last_char = tg['name'][-1:]
                tg_index = 0
                if tg_last_char.isdigit():
                    # get index of 1 ~ 9 for tgs(defined in Digit): tg1 ~ tg9
                    tg_index = int(tg_last_char)
                else:
                    # get index of a ~ z for tgs(defined in Alphabet): tga ~ tgz
                    tg_index = string.ascii_letters.index(tg_last_char) + 1
                tg['datapath_ip'] = testbed.testbed['parameters']["TG%s_DPIP" % tg_index]
                tg['datapath_if'] = testbed.testbed['parameters']["TG%s_DP_IF" % tg_index]
                tg['app_ip'] = testbed.testbed['parameters']["SP%s_APPIP" % tg_index]
            elif params_match_rule == 'full':
                # Get tg eth1 info from parameter like tga1-eth1/dc-tg3-eth1
                for key in testbed.testbed['parameters']:
                    if "%s-eth1" % tg['name'] == key:
                        tg['datapath_ip'] = testbed.testbed['parameters'][key]
                        break
                    if "%s-eth1" % tg['name'].split('-')[-1] == key:
                        tg['datapath_ip'] = testbed.testbed['parameters'][key]
                        break
                # Should be eth1 by default
                tg['datapath_if'] = "eth1"
                # To externally configure app_ip depend on what appliance you want to use.
                tg['app_ip'] = ""
            logging.info('%s: %s' % (tg['name'], tg))
    return tgs

def clearAllTgInfos(tgs):
    """
    Close the ssh sessions.
    """
    for tg in tgs:
        tg['tgsess'].close()
        del tg['tgsess']
        # del tg['datapath_ip']
        if hasattr(tg, 'datapath_ip'):
            del tg['datapath_ip']
        # del tg['datapath_if']
        if hasattr(tg, 'datapath_if'):
            del tg['datapath_if']
        # del tg['app_ip']
        if hasattr(tg, 'app_ip'):
            del tg['app_ip']

def pinging(src_tg, dst_tg, params=''):
    """
    ping from src to tgnfoD all the time.
    
    This function can be used like this:
    tgs = createAllTgInfos()
    pinging(tgs[0], tgs[1])
    """
    src_tg['tgsess'].execute("ping %s %s > /dev/null &" % (params, dst_tg['datapath_ip']))
    
def ping(src_tg, dst_tg, params='-c 4'):
    """
    ping some packets from src to dst.
    
    This function can be used like this:
    tgs = createAllTgInfos()
    ping(tgs[0], tgs[1] '-c 4 -s 40')
    
    If no packets are loss, return True, otherwise, return last three lines of ping out put.
    """
    ping_rt = src_tg['tgsess'].execute("ping %s %s" % (dst_tg['datapath_ip'], params))
    if '0% packet loss' in ping_rt.split('\r\n')[-2]:
        return True
    else:
        return False
    
def pingAbort(src_tg):
    """
    Kill all ping
    """
    src_tg['tgsess'].execute("pkill ping")

def sshLogin(src_tg, dst_tg):
    """
    Login dst_tg from src_tg by ssh.
    src_tg, dst_tg:
    They are generate by function createAllTgInfos().
    
    This function can be used like this:
    tgs = createAllTgInfos()
    sshLogin(tgs[0], tgs[1])
    """
    dst_ip = dst_tg['datapath_ip']
    un = dst_tg['login']
    pw = dst_tg['password']
    src_tg['tgsess'].execute_async('expect')
    src_tg['tgsess'].execute_async('set timeout 60')
    src_tg['tgsess'].execute_async('spawn ssh -o ConnectTimeout=30 -l %s %s' % (un, dst_ip))
    src_tg['tgsess'].execute_async('expect {')
    src_tg['tgsess'].execute_async('"*yes/no" { send "yes\r"; exp_continue}')
    src_tg['tgsess'].execute_async('"*password:" { send "%s\r" }' % pw)
    src_tg['tgsess'].execute_async('}')
    src_tg['tgsess'].execute_async('expect "#*"')
    src_tg['tgsess'].execute_async('send "pwd\r"')
    src_tg['tgsess'].execute_async('expect eof')
    src_tg['tgsess'].execute_completed()
    
def abortSshLogin(src_tg):
    """
    Abort ssh pid by send 'killall ssh'.
    """
    src_tg['tgsess'].abort_execute_async()

def sendTrafficsOnPortsByIperf(server_tg_infos, client_tg_infos, ports, protocol='tcp', bw='5M', duration=20, server_public_ip=''):
    """
    send traffics from client tg to server tg on <ports> for <duration> minutes.
    
    server_tg_infos, client_tg_infos:
    They are generate by function createAllTgInfos().
    
    ports: It is list like this ["53", "21", "23"]
    
    protocol: 'tcp' or 'udp'.
    
    duration: Unist is minute, default value is 10 minutes.
    
    This function can be used like this:
    all_tg_infos = createAllTgInfos()
    sendTrafficsOnPortsByIperf(all_tg_infos[0], all_tg_infos[1], ["53", "21", "23"])
    """
    if server_public_ip:
        server_ip = server_public_ip
        logging.info("server public ip is %s" % server_ip)
    else:
        server_ip = server_tg_infos['datapath_ip']
        logging.info("server ip is %s" % server_ip)
    
    #Copy file trgen.py to all tgs.
    for tgi in [server_tg_infos, client_tg_infos]:
        version = tgi['tgsess'].execute("python --version")
        logging.info("TG is %s" % tgi)
        logging.info("Version is %s" % version)
        if "Python 3" in version:
            file = "trgen_forPython3.py"
            tgi['tgsess'].execute("ls /usr/local/bin/trgen_forPython3.py")
            if tgi['tgsess'].execute("echo $?") != "0":
                doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin',
                      ['api/common/trgen_forPython3.py'])
                tgi['tgsess'].execute("chmod 755 /usr/local/bin/" + file)

        elif "Python 2" in version:
            file = "trgen.py"
            tgi['tgsess'].execute("ls /usr/local/bin/trgen.py")
            if tgi['tgsess'].execute("echo $?") != "0":
                doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin', ['api/common/trgen.py'])
                tgi['tgsess'].execute("chmod 755 /usr/local/bin/" + file)
        else:
            logging.warning("Check Python Version on TG")

    logging.info(" %s has been copied to traffic generators" % file)

    if protocol == 'tcp':
        # server - start the iperf on server.
        for port in ports:
            fName = "nohup_%s.out" % port
            server_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
            server_tg_infos['tgsess'].execute("nohup %s -s --ports %s > %s &" % (file,port, fName))
        logging.info("iperf server side started") 
        # Client - start the iperf on client.
        for port in ports:
            fName = "nohup_%s.out" % port
            client_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
            client_tg_infos['tgsess'].execute("nohup %s -c %s --ports %s -t %d > %s &" % (file,server_ip, port, duration, fName))
        logging.info("iperf client side started")
    else:
        # server - start the iperf on server in UDP mode.
        for port in ports:
            fName = "nohup_%s.out" % port
            server_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
            server_tg_infos['tgsess'].execute("nohup %s -s -u --ports %s > %s &" % (file,port, fName))
        logging.info("iperf server side started in udp mode.") 
        # Client - start the iperf on client in UDP mode.
        for port in ports:
            fName = "nohup_%s.out" % port
            client_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
            client_tg_infos['tgsess'].execute("nohup %s -c %s -u -b %s --ports %s -t %d > %s &" % (file,server_ip, bw, port, duration, fName))
        logging.info("iperf client side started in udp mode")
    
def abortSendTrafficsByIperf(server_tg_infos, client_tg_infos):
    """
    Send commnad "killall iperf" to abort the traffics generated by iperf.
    
    server_tg_infos, client_tg_infos:
    They are generate by function createAllTgInfos(), the format of server_tg_infos and client_tg_infos is like this:
    {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-tga', 'role': 'tgcli', 'login': 'root', 'password': '<redacted>',
     'id': 525L, 'tgsess': <session.Traffic_Generator object at 0x93b78ec>}
    """
    for tgs in [server_tg_infos, client_tg_infos]:
        tgs['tgsess'].execute("killall -9 iperf")
        time.sleep(1)
    

def sendTrafficsOnPortsByTcpPerf(server_tg_infos, client_tg_infos, ports, bw=5000000, duration=1200, endByte=10000000000, optimized=1, tcpwindow=None, number=1, server_public_ip=''):
    """
    send traffics from client tg to server tg on <ports> for <duration> minutes.
    
    server_tg_infos, client_tg_infos:
    They are generate by function createAllTgInfos().
    
    ports: a list of port at a time
    duration: Unit is seconds, default value is 600 seconds.
    
    This function can be used like this:
    all_tg_infos = createAllTgInfos()
    sendTrafficsOnPortsByTcpPerf(all_tg_infos[0], all_tg_infos[1], "53")
    """
    if server_public_ip:
        server_ip = server_public_ip
        logging.info("server public ip is %s" % server_ip)
    else:
        server_ip = server_tg_infos['datapath_ip']
        logging.info("server ip is %s" % server_ip)

    #Copy file trgen2.py to all tgs.
    for tgi in [server_tg_infos, client_tg_infos]:
        version = tgi['tgsess'].execute("python --version")
        logging.info("TG is %s" % tgi)
        logging.info("Version is %s" % version)
        if "Python 3" in version:
            file = "trgen2_forPython3.py"
            tgi['tgsess'].execute("ls /usr/local/bin/trgen2_forPython3.py")
            if tgi['tgsess'].execute("echo $?") != "0":
                doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin',
                      ['api/common/trgen2_forPython3.py'])
                tgi['tgsess'].execute("chmod 755 /usr/local/bin/" + file)

        elif "Python 2" in version:
            file = "trgen2.py"
            tgi['tgsess'].execute("ls /usr/local/bin/trgen2.py")
            if tgi['tgsess'].execute("echo $?") != "0":
                doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin', ['api/common/trgen2.py'])
                tgi['tgsess'].execute("chmod 755 /usr/local/bin/" + file)
        else:
            logging.warning("Check Python Version on TG")

    logging.info(" %s has been copied to traffic generators" % file)

    # nohup command > /path/to/nohup_logfile 2>&1 &
    # server - start the tcpperf on server.
    for port in ports:
        fName = 'nohup_{0}.out'.format(port)
        # clear the nohup_<port>.out file
        server_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
        # Start the server
        server_tg_infos['tgsess'].execute("nohup %s -s -p %s > %s &" % (file,port, fName))
        logging.info("tcpperf -s %s" % port)

    # Client - start the tcpperf on client.
    for port in ports:
        fName = 'nohup_{0}.out'.format(port)
        # clear the nohup_<port>.out file
        client_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
        seed = 0
        if not optimized:
            seed = random.randint(1, 666)
        # Start the client
        client_tg_infos['tgsess'].execute("nohup %s -c %s -p %s -d %s -r %s -e %s -i %s -tw %s -n %s > %s &" % (file,server_ip, port, duration, bw, endByte, seed, tcpwindow, number, fName))
        logging.info("tcpperf -c %s %s -d %s -r %s -e %s -i %s -tw %s -n %s" % (server_ip, port, duration, bw, endByte, seed, tcpwindow, number))

    
def abortSendTrafficsByTcpPerf(server_tg_infos, client_tg_infos):
    """
    Send commnad "killall tcpperf" to abort the traffics generated by tcpperf.
    
    server_tg_infos, client_tg_infos:
    They are generate by function createAllTgInfos(), the format of server_tg_infos and client_tg_infos is like this:
    {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-tga', 'role': 'tgcli', 'login': 'root', 'password': '<redacted>',
     'id': 525L, 'tgsess': <session.Traffic_Generator object at 0x93b78ec>}
    """
    for tgs in [server_tg_infos, client_tg_infos]:
        tgs['tgsess'].execute("killall -9 tcpperf")
        time.sleep(1)
    
    
def getTcpPerfStats(tg_infos, ports):
    ''' gets data from the traffic generator
    ports are used to generate the filename to get 
    returns a list of traffic flows data'''
    retList = []
    for port in ports:
        fName = 'nohup_{0}.out'.format(port)
        retVal = tg_infos['tgsess'].execute("cat {0}".format(fName))
        retList.append(retVal)

    return retList
    
    
def sendCiffsSmbTraffic(server_tg_infos, client_tg_infos, smbUn, smbPw, fileName, direction='get'):
    """
    get or put Ciffs traffics from server tg to client.
    Must pip install pysmb on client TG
    server_tg_infos, client_tg_infos:
    They are generate by function createAllTgInfos().    
    smbUn and smbPw will be used for the SMB server
    filename will be transfered from ciffs samba server TG to client TG
    direction get or put for retriev or send from or to server tg
    This function can be used like this:
    all_tg_infos = createAllTgInfos()
    sendCiffsSmbTraffic(server_tg_infos, client_tg_infos, smbUn, smbPw, fileName, direction='get')
    """
    server_ip = server_tg_infos['datapath_ip']
    logging.info("server ip is %s" % server_ip)
    
    #Copy file trgen3.py and smb_driver.py to server tgs.
    tgi = client_tg_infos
    tgi['tgsess'].execute("ls /usr/local/bin/trgen3.py")
    if tgi['tgsess'].execute("echo $?") != "0":
        doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin', ['api/common/trgen3.py'])
        tgi['tgsess'].execute("chmod 755 /usr/local/bin/trgen3.py")
    tgi['tgsess'].execute("ls /usr/local/bin/smb_driver.py")
    if tgi['tgsess'].execute("echo $?") != "0":
        doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin', ['api/common/smb_driver.py'])
        tgi['tgsess'].execute("chmod 755 /usr/local/bin/smb_driver.py")

    logging.info("trgen3.py has been copied to traffic generator")        
    # Client - start smb_driver.py on client.
    fName = "nohup_smbInfo.out"
    tgi['tgsess'].execute("cat /dev/null > %s" % fName)
    tgi['tgsess'].execute("nohup trgen3.py -s %s -u %s -p %s -f %s -d %s > %s &" % (server_ip, smbUn, smbPw, fileName, direction, fName))
    logging.info("smb_driver client side started")
    
def abortCiffsSmbTraffic(client_tg_infos):
    """
    Send commnad "killall smb_driver" to abort the traffics generated by iperf.
    
    client_tg_infos:
    They are generate by function createAllTgInfos(), the format of server_tg_infos and client_tg_infos is like this:
    {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'sel-tga', 'role': 'tgcli', 'login': 'root', 'password': '<redacted>',
     'id': 525L, 'tgsess': <session.Traffic_Generator object at 0x93b78ec>}
    """
    tgs = client_tg_infos
    tgs['tgsess'].execute("killall -9 smb_driver.py")
    tgs['tgsess'].execute("killall -9 trgen3.py")
    time.sleep(1)

def pinginternet(src_tg, dst=(lab_credentials.get('ip_0385')), src_int=None, params='-c 4'):
    """
    ping some packets from src tg to Internet.

    This function can be used like this:
    tgs = createAllTgInfos()
    ping(tgs[0], dst="<redacted-ip>", src_int="eth1" '-c 4')
    """
    if src_int is None:
        src_int = src_tg['datapath_ip']
    ping_rt = src_tg['tgsess'].execute("ping -I %s %s %s" % (src_int, dst, params))