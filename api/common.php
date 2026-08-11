<?php
declare(strict_types=1);
session_start();
function envv(string $key,string $fallback=''):string{static $e=null;if($e===null){$e=[];$f=dirname(__DIR__).'/.env';if(is_file($f))foreach(file($f,FILE_IGNORE_NEW_LINES|FILE_SKIP_EMPTY_LINES)as $l){if(str_starts_with(trim($l),'#')||!str_contains($l,'='))continue;[$k,$v]=explode('=',$l,2);$e[trim($k)]=trim($v);}}return $e[$key]??getenv($key)?:$fallback;}
function json(array $d,int $s=200):never{http_response_code($s);header('Content-Type: application/json; charset=utf-8');echo json_encode($d,JSON_UNESCAPED_UNICODE);exit;}
function body():array{$raw=file_get_contents('php://input');return $raw?(json_decode($raw,true)?:[]):$_POST;}
function db():PDO{static $p=null;if($p)return $p;$p=new PDO('mysql:host='.envv('DB_HOST','127.0.0.1').';dbname='.envv('DB_NAME','agribridge_ai').';charset=utf8mb4',envv('DB_USER','root'),envv('DB_PASS',''),[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]);return $p;}
function demo():bool{return envv('PLANTNET_API_KEY')==='';}
function auth():int{if(empty($_SESSION['user_id']))json(['error'=>'Please sign in first'],401);return(int)$_SESSION['user_id'];}
function uploadImage():array{if(empty($_FILES['image'])||$_FILES['image']['error']!==UPLOAD_ERR_OK)json(['error'=>'Please upload a valid image.'],422);$f=$_FILES['image'];if($f['size']>8*1024*1024)json(['error'=>'Image must be smaller than 8 MB.'],422);$mime=(new finfo(FILEINFO_MIME_TYPE))->file($f['tmp_name']);if(!in_array($mime,['image/jpeg','image/png','image/webp']))json(['error'=>'Use JPG, PNG or WEBP.'],422);return$f;}
