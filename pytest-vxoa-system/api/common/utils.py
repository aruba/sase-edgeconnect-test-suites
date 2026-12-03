import lab_credentials
import pexpect
from socket import AF_INET, SOCK_DGRAM
import socket
import struct
import random, string
import logging
import re
import pyclbr
import glob
import urllib.request, urllib.parse, urllib.error
import os
import time
import glob
import sys
import ast

def auto_find_module(pattern, base_path=None):
    """
    Find all modules matching the given pattern and return (module_name, class_name) tuples.

    Uses a hybrid approach:
    - First tries pyclbr (fast but may fail on complex imports)
    - Falls back to AST parsing (slower but reliable)

    Args:
        pattern: File pattern (e.g., 'api/gms/*.py')
        base_path: Root of the package (defaults to repo root)

    Yields:
        Tuples of (module_name, class_name)
    """
    if base_path is None:
        # Use the directory of this file as the base path (go up two levels from api/common to repo root)
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    # Add base_path to sys.path if not already there
    if base_path not in sys.path:
        sys.path.insert(0, base_path)

    # Compose the full search path
    search_path = os.path.join(base_path, pattern)
    errors = []

    for file in glob.glob(search_path, recursive=True):
        if file.endswith('.py') and not file.endswith('__init__.py'):
            # Compute the module name relative to base_path
            rel_path = os.path.relpath(file, base_path)
            mod_name = rel_path[:-3].replace(os.sep, '.')

            try:
                # Try pyclbr first (it's faster)
                classes = []
                try:
                    classes_dict = pyclbr.readmodule(mod_name, path=[base_path])
                    classes = list(classes_dict.keys())
                except:
                    pass

                # If pyclbr fails or returns nothing, use AST parsing
                if not classes:
                    try:
                        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()

                        # Parse and extract classes in one pass
                        tree = ast.parse(content, filename=file)
                        classes = [node.name for node in ast.walk(tree)
                                 if isinstance(node, ast.ClassDef)]
                    except SyntaxError:
                        classes = []

                for c in classes:
                    yield (mod_name, c)

            except Exception as e:
                error_msg = f"Could not read classes from {file}: {e}"
                errors.append(error_msg)
                logging.warning(error_msg)

class Singleton(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]

class CaseData(object, metaclass=Singleton):
    pass

def doScp(user, password, host, path, files, to_local=False):
    """
    copy files to remote server or to local.
    user: ssh user name
    password: password of the user
    host: ip address of the remote server
    path: The path in remote where the files copy to or from.
    files: list of files to be copied or single file.
    """
    if to_local == False:
        fnames = ' '.join(files)
        child = pexpect.spawn('scp %s %s@%s:%s' % (fnames, user, host,path))
    else:
        fnames = files
        child = pexpect.spawn('scp %s@%s:%s%s .' % (user, host, path, fnames))
    print('scp %s %s@%s:%s' % (fnames, user, host,path))
    i = child.expect(['assword:', r"yes/no"], timeout=60)
    if i == 0:
        child.sendline(password)
    elif i == 1:
        child.sendline("yes")
        child.expect("assword:", timeout=30)
        child.sendline(password)
    data = child.read()
    print(data)
    child.close()

def getUTCTime(Ntp_server):
    """
    Get a time from ntp server.
    Return the time in seconds since the epoch as a floating point number, like this:1366254058
    """
    # # Set the socket parameters 
    port = 123
    buf = 1024
    address = (Ntp_server, port)
    data = '\x1b' + 47 * '\0'

    # reference time (in seconds since 1900-01-01 00:00:00)
    TIME1970 = 2208988800 # 1970-01-01 00:00:00

    # connect to server
    client = socket.socket(AF_INET, SOCK_DGRAM)
    client.sendto(data, address)
    data, address = client.recvfrom(buf)

    t = struct.unpack( "!12I", data )[10]
    t -= TIME1970
    return t

def genRandomChar(str_type=None, length=None):
    """
    Generate a random alphabet string or special characters or mixed characters.
    str_type: "alphabet" and "spec_char" are accepted. "str_type=None" indicate all alphabets and special characters.
    length: the length of random string. "length=None" indicate that all characters in specified string type will be return. 
    Return: the random string.
    """
    randomstr = ''
    if str_type == "alphabet":
        char_group = string.ascii_letters
    elif str_type == "spec_char":
        char_group = string.punctuation
    else:
        char_group = string.ascii_letters + string.punctuation
        
    if length == None:
        randomstr = char_group
    else:
        while len(randomstr) < length:
            temp = char_group[random.randint(0,len(char_group)-1)]
            randomstr = randomstr.join(['',temp])
    return randomstr

def is_valid_ipv4_addr(address):
    """
    Check if the string is valid ipv4 address
    return: True/False
    """
    try:
        addr= socket.inet_aton(address)
    except socket.error:
        return False
    return address.count('.') == 3

class StepGenerator(object):
    """
    Generate the test steps automatically.
    desc_str: The string of testcase title.
    Note: You must instantiate this class when the testcase calling this API to generate the test steps.
    """
    def __init__(self,desc_str):
        self.num = 1
        s = desc_str
        logging.info("\033[1;33;40m%s\033[0m" % s)

    def genStep(self,string):
        """
        Generate the test steps automatically.
        string: The step content.
        """
        s = "Step " + str(self.num) + ": " + string
        self.num += 1
        logging.info("\033[1;33;40m%s\033[0m" % s)
    
    def genInfo(self,s):
        logging.info("\033[1;37m%s\033[0m" % s)
        
    def genWarning(self,s):
        logging.warning("\033[1;35;40m%s\033[0m" % s)

def convert_uptime(uptime_str):
    """
    Convert the uptime string to seconds.
    uptime_str: the uptime string, such as: "1d 2h 3m 4s", "1h 2m 3s", "1m 2s" and "1s"
    message: The message which is used to logging info.
    Return: return seconds(type is int) according to the uptime_str parameter
    """
    conv_sec_formula = lambda d,h,m,s: d*60*60*24 + h*60*60 + m*60 + s
    uptime_strs = uptime_str.split()
    uptime_values = [0,0,0,0]
    num = -1
    for i in uptime_strs:
        uptime_slice = re.match(r'(^\d{1,2})(\D$)', uptime_strs[num])
        uptime_values[num] = int(uptime_slice.group(1))
        num -= 1
    uptime_sec = conv_sec_formula(uptime_values[0],uptime_values[1],uptime_values[2],uptime_values[3])
    return uptime_sec

def compare_uptime(uptime_str1, uptime_str2, time_error):
    uptime1 = convert_uptime(uptime_str1)
    uptime2 = convert_uptime(uptime_str2)
    uptime_delta = abs(uptime1-uptime2)
    logging.info("The time delta of '%s' and '%s' is %s seconds, the allowed time error range 0~%s seconds." % (uptime_str1, uptime_str2, uptime_delta, time_error))
    return uptime_delta <= time_error
    
def genIpAddr(qty=1, exception=None):
    reservation_list = [("0.0.0.0")]
    if exception:
        reservation_list.extend(exception)
    ip_list = []
    i = 1
    while i <= qty:
        while True:
            byte1 = random.randint(1,223)
            if byte1 not in [127]: break
        ip_addr = "%s.%s.%s.%s" % (byte1,random.randint(0,255),random.randint(0,255),random.randint(1,254))
        if ip_addr not in reservation_list and ip_addr not in ip_list:
            ip_list.append(ip_addr)
            i += 1
    return ip_list

def netmaskConvertor(mask, cidr=True):
    """
    Convert the netmask
    mask: input netmask
    cidr: True: "255.255.0.0"->"16"; False: "16"->"255.255.0.0"
    """
    if cidr:
        return str(bin(struct.unpack('!L',socket.inet_aton(mask))[0]).count("1"))
    else:
        return socket.inet_ntoa(struct.pack(">L", (1<<32) - (1<<32>>int(mask))))

def elmCount(l):
    """
    count element occurence in list l
    """
    s = set(l)
    l_count = {}
    for e in s:
        l_count[e] = l.count(e)
    return l_count

def negValue(valid_type, valid_range=None, allow_null=False):
    """
    According to the valid_range to generate a list of negative value.
    valid_type: allow string type: number, alphabet
    valid_range: eg. [min num, max num]. A list of valid value, if valid_type = 'number', valid_range must not be None.
    allow_null: True/False
    Return: a list of negative value
    """
    neg_value = []
    if valid_type == "number":
        values = [random.randint(int(valid_range[0])-10, int(valid_range[0]-1)), random.randint(int(valid_range[1]+1), int(valid_range[1])+10),
                genRandomChar("alphabet", 2), genRandomChar("spec_char", 2)]
        for val in values:
            neg_value.append(val)
    elif valid_type == "alphabet":
        pass
    elif valid_type == 'YYYY/MM/DD':
        neg_value = [genRandomChar(length=1), '2014:12:02', '10/10/2014', '10-10-2014']
    elif valid_type == 'HH:MM:SS':
        neg_value = [genRandomChar(length=1), random.randint(1,12), '07:42', '12.12.12', '24:00:00', '23:61:00', '23:16:61']
    if not allow_null:
        neg_value.append('\ue003')
    return neg_value
        
def getImages(branch='', num=1):
    """
    Get a list of valid images version.
    branch: image branch, e.g. "7.0", "0.0"
    num: number of images returned, default is 1, None means returning all images version
    return: a list of valid images version
    """
    url = "http://hq-img-srv/builds/latest"
    version_regex_str = "\d+\.\d+\.\d+\.\d+_\d+[p]?"
    resp = urllib.request.urlretrieve(url)
    with open(resp[0]) as f:
        content = f.readlines()
    patt = re.compile("image\-"+version_regex_str+"\.img")
    matches = patt.findall(str(content))
    unique_matches = [x for x in list(set(matches)) if "image-"+branch in x]
    unique_matches = [re.findall(version_regex_str, x)[0] for x in unique_matches]
    unique_matches.sort(reverse=True)
    return unique_matches[0:num]

def genInvalidIPsMsgs(**msgs):
    """
    The key of dict '***msgs' can be fmt_ty_rng, lpbk, mlcst.
    The mean of value for key 'fmt_ty_rng' is like this: IP address must be four decimal numbers, each ranging from 0 to 255, separated by dots
    The mean of value for key 'lpbk' is like this: IP address is a loopback address
    The mean of value for key 'mlcst' is like this: IP address is a multicast address
    """
    ips_msgs1 = []
    ips_msgs2 = []
    if 'fmt_ty_rng' in msgs:
        ips_msgs2.append([msgs['fmt_ty_rng'],['192.168.1.256', '202.96.128', genRandomChar(length=4)]])
    if 'lpbk' in msgs:
        ips_msgs2.append([msgs['lpbk'],[(lab_credentials.get('ip_2727'))]])
    if 'mlcst' in msgs:
        ips_msgs2.append([msgs['mlcst'],[(lab_credentials.get('ip_3140'))]])
    for ips_msg in ips_msgs2:
        for ip in ips_msg[1]:
            ips_msgs1.append([ip, ips_msg[0]])
    return [ips_msgs1, ips_msgs2]

def __suffix(d):
    return 'th' if 11<=d<=13 else {1:'st',2:'nd',3:'rd'}.get(d%10, 'th')

def custom_strftime(t, format):
    """
    Return the datetime string in which the date has suffix: 1st, 2nd, 5th ...
    :param format: strftime format string
    :param t: datetime
    :return: string in which the date has suffix: 1st, 2nd, 5th ...
    """
    return t.strftime(format).replace('DAYSUFFIX', str(t.day) + __suffix(t.day))

def waitDownloadFinished(filename, interval = 1, times = 10):
    i = 0
    while i < times:
        if not os.path.exists(filename):
            time.sleep(interval)
            i += 1
            continue
        return True
    return False

def localTzname():
    """
    Return local timezone name, the format like this:"Etc/GMT-8".
    This name is used to generate tzinfo through sentence "tz = pytz.timezone('Etc/GMT-8')".
    """
    if time.daylight:
        offsetHour = time.altzone / 3600
    else:
        offsetHour = time.timezone / 3600
    return 'Etc/GMT%+d' % offsetHour

def printCliError(msg):
    """
    Print cli error which starts with "%" if any.
    msg: msg for validation
    """
    if re.findall(r'^%', msg, re.MULTILINE):
        logging.info("Cli error: " + msg)

def compareVersion(curVer, comVer):
    if curVer[-1].isalpha():
        curVer = curVer[:-1]  #Excluding additional char g or p present at the end for gcov and private builds
    curVer_list = re.split(r'\.|_', curVer)
    comVer_list = re.split(r'\.|_', comVer)
    for i in range(len(curVer_list)):
        if len(curVer_list[i]) < 2:
            if curVer_list[i] == '0' and curVer_list[0] == '0':
                # convert to be 99 for trunk
                curVer_list[i] = '99'
            else:
                # append 0 to be prefix
                curVer_list[i] = '0' + curVer_list[i]
    for i in range(len(comVer_list)):
        if len(comVer_list[i]) < 2:
            if comVer_list[i] == '0' and comVer_list[0] == '0':
                # convert to be 99 for trunk
                comVer_list[i] = '99'
            else:
                # append 0 to be prefix
                comVer_list[i] = '0' + comVer_list[i]
    curVer = ''.join(curVer_list)
    comVer = ''.join(comVer_list)
    for i in range(len(curVer) - len(comVer)):
        # append 0 to the end
        comVer += '0'
    return int(curVer) >= int(comVer)

def sort_key_func(item):
    """ Helper function used to sort list of dicts

    :param item: dict
    :return: sorted list of tuples (k, v)
    """
    pairs = []
    for k, v in item.items():
        pairs.append((k, v))
    return sorted(pairs)