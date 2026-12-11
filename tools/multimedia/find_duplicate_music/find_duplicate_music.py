#!/usr/bin/env python3
import argparse
import hashlib
import os
from collections import defaultdict
from pathlib import Path

# 検索対象とする音楽ファイルの拡張子
AUDIO_EXTENSIONS = {
    ".mp3",
    ".flac",
    ".wav",
    ".m4a",
    ".aac",
    ".ogg",
    ".alac",
    ".aiff",
}


def calculate_hash(filepath: Path, chunk_size: int = 65536) -> str:
    """ファイルのSHA-256ハッシュ値を計算する"""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_duplicate_music(target_path: Path):
    if not target_path.exists():
        print(f"エラー: 指定されたディレクトリが存在しません: {target_path}")
        return
    if not target_path.is_dir():
        print(f"エラー: 指定されたパスはディレクトリではありません: {target_path}")
        return

    print(f"スキャン開始: {target_path} (サブフォルダを含めて再帰検索)")

    # 1. サイズごとのファイル一覧を作成（os.walk でサブフォルダも自動的に再帰走査）
    size_map = defaultdict(list)
    total_scanned = 0

    for root, _, files in os.walk(target_path):
        for filename in files:
            file_path = Path(root) / filename
            if file_path.suffix.lower() in AUDIO_EXTENSIONS:
                try:
                    size = file_path.stat().st_size
                    if size > 0:
                        size_map[size].append(file_path)
                        total_scanned += 1
                except (PermissionError, FileNotFoundError):
                    continue

    print(f"スキャン完了: 合計 {total_scanned} 個の音楽ファイルを検出")

    # 2. サイズが同一の候補のみハッシュ計算
    duplicates = defaultdict(list)
    candidates = [paths for paths in size_map.values() if len(paths) > 1]

    for candidate_list in candidates:
        for file_path in candidate_list:
            try:
                file_hash = calculate_hash(file_path)
                duplicates[file_hash].append(file_path)
            except (PermissionError, FileNotFoundError):
                continue

    # 3. 重複グループ（2ファイル以上一致）の出力
    found_duplicates = {k: v for k, v in duplicates.items() if len(v) > 1}

    if not found_duplicates:
        print("\n重複している音楽ファイルは見つかりませんでした。")
        return

    print(f"\n検出結果: {len(found_duplicates)} 組の重複が見つかりました。\n")
    for idx, (file_hash, paths) in enumerate(found_duplicates.items(), start=1):
        print(f"--- [グループ {idx}] (Hash: {file_hash[:10]}...) ---")
        for p in paths:
            print(f"  {p}")
    print("\n---------------------------------------------------")


def main():
    parser = argparse.ArgumentParser(
        description="重複している音楽ファイルを再帰的に検索します。"
    )
    # 引数を省略した場合はカレントディレクトリ (Path.cwd()) がデフォルト
    parser.add_argument(
        "directory",
        nargs="?",
        default=Path.cwd(),
        type=Path,
        help="検索対象のディレクトリパス (省略時は実行ディレクトリ)",
    )

    args = parser.parse_args()
    find_duplicate_music(args.directory.resolve())


if __name__ == "__main__":
    main()
