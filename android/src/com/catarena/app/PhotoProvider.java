package com.catarena.app;

import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.*;

/** Cho ứng dụng camera ghi ảnh chụp vào thư mục tạm của game (một file duy nhất, chỉ app được cấp quyền mới mở được). */
public class PhotoProvider extends ContentProvider {
  static final Uri URI = Uri.parse("content://com.catarena.app.photo/photo.jpg");
  static File file(Context c) { return new File(c.getCacheDir(), "photo.jpg"); }
  public boolean onCreate() { return true; }
  public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException { return ParcelFileDescriptor.open(file(getContext()), ParcelFileDescriptor.parseMode(mode)); }
  public String getType(Uri u) { return "image/jpeg"; }
  public Cursor query(Uri u, String[] p, String s, String[] a, String o) { return null; }
  public Uri insert(Uri u, ContentValues v) { return null; }
  public int delete(Uri u, String s, String[] a) { return 0; }
  public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
