#!/usr/bin/env bash

set -euo pipefail

# ffmpeg の存在確認
if ! command -v ffmpeg &> /dev/null; then
    echo "エラー: ffmpeg がインストールされていません。" >&2
    echo "Ubuntu/Debian: sudo apt install ffmpeg" >&2
    echo "macOS:         brew install ffmpeg" >&2
    exit 1
fi

# 変換実行関数
convert_file() {
    local input="$1"

    # 大文字小文字を問わず .mp4 拡張子かチェック
    if [[ ! "$input" =~ \.[mM][pP]4$ ]]; then
        return 0
    fi

    if [ ! -f "$input" ]; then
        echo "スキップ（ファイルが存在しません）: $input" >&2
        return 0
    fi

    # 元ファイルと同じディレクトリ・同じベース名で .mp3 を生成
    local output="${input%.*}.mp3"

    echo "変換中: $input -> $output"
    ffmpeg -y -hide_banner -loglevel error -stats -i "$input" -vn -c:a libmp3lame -q:a 2 "$output"
    echo "完了: $output"
}

# 1. 引数が空の場合は、カレントディレクトリ直下の *.mp4 を対象にする
if [ "$#" -eq 0 ]; then
    shopt -s nullglob nocaseglob
    targets=( *.mp4 )
    shopt -u nullglob nocaseglob

    if [ ${#targets[@]} -eq 0 ]; then
        echo "対象となる MP4 ファイルがカレントディレクトリに見つかりませんでした。"
        exit 0
    fi

    for file in "${targets[@]}"; do
        convert_file "$file"
    done
    exit 0
fi

# 2. 引数が指定された場合の処理（ファイルまたはディレクトリ）
for target in "$@"; do
    if [ -d "$target" ]; then
        # ディレクトリが指定された場合、その直下の MP4 を探索
        shopt -s nullglob nocaseglob
        dir_files=( "$target"/*.mp4 )
        shopt -u nullglob nocaseglob

        if [ ${#dir_files[@]} -eq 0 ]; then
            echo "ディレクトリ内に MP4 が見つかりませんでした: $target" >&2
            continue
        fi

        for file in "${dir_files[@]}"; do
            convert_file "$file"
        done
    elif [ -f "$target" ]; then
        convert_file "$target"
    else
        echo "スキップ（存在しないパスです）: $target" >&2
    fi
done
